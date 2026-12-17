import sys
import unittest
from contextlib import nullcontext
from types import SimpleNamespace as NS
from unittest.mock import Mock,patch
from h3neo_studio import runtime

class VideoButton(unittest.TestCase):
    def setUp(self):
        self.state=Mock()
        fake={'modules':NS(shared=NS(state=self.state)),
              'modules.call_queue':NS(queue_lock=nullcontext()),
              'modules_forge':NS(main_thread=NS(run_and_wait_result=lambda work:work()))}
        ctx=patch.dict(sys.modules,fake)
        ctx.start()
        self.addCleanup(ctx.stop)
        for key in ('mine','other'):
            self.addCleanup(runtime.release,key)

    def test_pending(self):
        render=Mock()
        runtime.interrupt('mine')
        self.assertIsNone(runtime.job(render,ticket='mine')[0])
        render.assert_not_called()
        self.state.interrupt.assert_not_called()

    def test_ticket(self):
        def render():
            runtime.interrupt('other')
            self.state.interrupt.assert_not_called()
            runtime.interrupt('mine')
            return None,'Stopped'
        runtime.job(render,ticket='mine')
        self.state.interrupt.assert_called_once()
        self.assertIsNone(runtime._current)
        self.assertFalse(runtime.ACTIVE.is_set())

    def test_cancel_before_first_sample(self):
        from h3neo_studio.meter import meter
        def process_images_inner():
            runtime.interrupt('mine')
            samples_ddim=None
            for x_sample in samples_ddim:
                pass
        with patch.object(runtime.traceback,'print_exc') as log:
            path,status=runtime.job(process_images_inner,ticket='mine')
            log.assert_not_called()
        self.assertIsNone(path)
        self.assertIn('cancelled',status)
        self.assertIn('Cancelled',meter.display())
        self.state.end.assert_called_once()
        self.assertFalse(runtime.ACTIVE.is_set())
        self.assertIsNone(runtime._current)
        self.assertEqual(runtime.job(lambda:('next.mp4','ok'),ticket='other')[0],'next.mp4')

    def test_unrequested_empty_sampler_is_error(self):
        def process_images_inner():
            samples_ddim=None
            for x_sample in samples_ddim:
                pass
        with patch.object(runtime.traceback,'print_exc') as log:
            self.assertIn('NoneType',runtime.job(process_images_inner,ticket='mine')[1])
            log.assert_called_once()

    def test_unrelated_error_after_interrupt(self):
        def render():
            runtime.interrupt('mine')
            return list(None)
        with patch.object(runtime.traceback,'print_exc') as log:
            self.assertIn('NoneType',runtime.job(render,ticket='mine')[1])
            log.assert_called_once()
