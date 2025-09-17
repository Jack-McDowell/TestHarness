from concurrent.futures import ThreadPoolExecutor
import time

from .test_config import TestConfig
from .vm import Vm

def run_test(vm: Vm, test_config: TestConfig):
    """
    Run a single test step on a VM.

    :param step: The test step to run.
    :param vm: The VM on which to run the test step.
    :param test_config: The overall test configuration.
    """
    vm.revert()

    if not vm.check_online():
        vm.logger.info(f"Turning on VM '{vm}'")
        vm.start()
        
        try:
            vm.wait_for_online(300, False)
        except:
            vm.logger.error(f"VM never came online!")
            return

    for step in test_config.test_steps:
        try:
            step.run(vm, test_config)
            vm.wait_for_online()
        except Exception as e:
            vm.logger.error(f"Error during test step '{step}': {e}. Tests aborted.")
            break

    vm.logger.info(f"All test steps completed")

def run_tests(test_config: TestConfig):
    """
    Run the test steps defined in the test configuration on all VMs.

    :param test_config: The test configuration containing environment and test steps.
    """

    with ThreadPoolExecutor(max_workers=test_config.environment.max_threads) as executor:
        futures = [
            executor.submit(run_test, vm, test_config)
            for vm in test_config.environment.vms.values()
        ]

        for future in futures:
            future.result()
