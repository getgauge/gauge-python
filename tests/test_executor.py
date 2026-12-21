import unittest

from getgauge.executor import create_execution_status_response, execute_method, run_hook
from getgauge.registry import HookInfo, StepInfo


class StepsAndHooksInClass:
    def __init__(self):
        self.calls = []

    def hook_without_context(self):
        self.calls.append('hook without context')

    def hook_with_context(self, context):
        self.calls.append(('hook with context', context))

    def step_with_param(self, param):
        self.calls.append(('step', param))


def _hook_in_class(instance, impl):
    hook = HookInfo(None, impl, 'step_impl.py')
    hook.instance = instance
    return hook


class ExecutorTests(unittest.TestCase):
    def test_run_hook_in_class_without_context_param(self):
        instance = StepsAndHooksInClass()
        hook = _hook_in_class(instance, StepsAndHooksInClass.hook_without_context)

        response = run_hook(None, [hook], 'execution info')

        self.assertFalse(response.executionResult.failed, response.executionResult.errorMessage)
        self.assertEqual(['hook without context'], instance.calls)

    def test_run_hook_in_class_with_context_param(self):
        instance = StepsAndHooksInClass()
        hook = _hook_in_class(instance, StepsAndHooksInClass.hook_with_context)

        response = run_hook(None, [hook], 'execution info')

        self.assertFalse(response.executionResult.failed, response.executionResult.errorMessage)
        self.assertEqual([('hook with context', 'execution info')], instance.calls)

    def test_run_hook_outside_class(self):
        calls = []
        hooks = [HookInfo(None, lambda: calls.append('no context'), ''),
                 HookInfo(None, lambda context: calls.append(context), '')]

        response = run_hook(None, hooks, 'execution info')

        self.assertFalse(response.executionResult.failed, response.executionResult.errorMessage)
        self.assertEqual(['no context', 'execution info'], calls)

    def test_execute_step_in_class_with_param(self):
        instance = StepsAndHooksInClass()
        step = StepInfo('Step <a>', 'Step {}', StepsAndHooksInClass.step_with_param, 'step_impl.py', None)
        step.instance = instance
        response = create_execution_status_response()

        execute_method(['value'], step, response)

        self.assertFalse(response.executionResult.failed, response.executionResult.errorMessage)
        self.assertEqual([('step', 'value')], instance.calls)


if __name__ == '__main__':
    unittest.main()
