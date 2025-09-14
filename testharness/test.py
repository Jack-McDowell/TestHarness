import threading

from .config import TestConfig
from .vm import Vm
from concurrent.futures import ThreadPoolExecutor

def run_test(vm: Vm, test_config: TestConfig):
    """
    Run a single test step on a VM.

    :param step: The test step to run.
    :param vm: The VM on which to run the test step.
    :param test_config: The overall test configuration.
    """

    for step in test_config.test_steps:
        try:
            step.run(vm, test_config)
            vm.wait_for_online()
        except Exception as e:
            vm.logger.error(f"Error during test step '{step}' on VM '{vm}': {e}. Tests aborted.")
            break

    vm.logger.info(f"All test steps completed for VM '{vm}'")

def run_tests(test_config: TestConfig):
    """
    Run the test steps defined in the test configuration on all VMs.

    :param test_config: The test configuration containing environment and test steps.
    """

    with ThreadPoolExecutor(max_workers=test_config.environment.max_threads) as executor:
        futures = [
            executor.submit(run_test, vm, test_config)
            for vm in test_config.environment.vms
        ]

        for future in futures:
            future.result()
