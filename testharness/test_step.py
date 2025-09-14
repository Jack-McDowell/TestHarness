import time

from .vm import Vm
from .config import TestConfig

class TestStep:
    def __init__(self):
        pass

    def run(self, vm: Vm, test_config):
        raise NotImplementedError
    
    def from_json(data: dict) -> 'TestStep':
        step_type = data.get("type", "").lower()

        if step_type == "command":
            return Command(
                command=data["command"],
                output_file=data.get("output_file", None),
                timeout=data.get("timeout", 300)
            )
        elif step_type == "reboot":
            return Reboot()
        elif step_type == "get_file":
            return GetFile(
                remote_path=data["remote_path"]
            )
        elif step_type == "put_file":
            return PutFile(
                local_path=data["local_path"],
                remote_path=data["remote_path"]
            )
        elif step_type == "sleep":
            return Sleep(
                duration=data["duration"]
            )
        else:
            raise ValueError(f"Unknown test step type: {step_type}")

class Command(TestStep):
    def __init__(self, command: list[str], output_file: str, timeout: int = 300):
        super().__init__()

        self.command = command
        self.capture_output_as = output_file
        self.timeout = timeout  # Timeout in seconds

    def run(self, vm: Vm, test_config: TestConfig):
        """
        Run the command on the specified VM.

        :param vm: The VM on which to run the command.
        """

        vm.logger.info(f"Running command on VM '{vm}': {self.command}")

        if not self.capture_output_as is None:
            command_strs = f"cmd /c \"{self.command}\" > {self.capture_output_as} 2>&1"
        else:
            command_strs = self.command

        vm.run_command(command_strs, self.timeout)
 
        if self.capture_output_as:
            vm.logger.info(f"Retrieving output of command on VM '{vm}' from '{self.capture_output_as}'")

            local_path = test_config.get_output_path_for(vm, self.capture_output_as)

            vm.get_file(self.capture_output_as, local_path)

class Reboot(TestStep):
    def __init__(self):
        super().__init__()

    def run(self, vm: Vm, test_config: TestConfig):
        """
        Reboot the specified VM.

        :param vm: The VM to reboot.
        """

        vm.logger.info(f"Rebooting VM '{vm}'")

        vm.reboot()

class GetFile(TestStep):
    def __init__(self, remote_path: str):
        super().__init__()

        self.remote_path = remote_path

    def run(self, vm: Vm, test_config: TestConfig):
        """
        Retrieve a file from the specified VM.

        :param vm: The VM from which to retrieve the file.
        """

        local_path = test_config.get_output_path_for(vm, self.remote_path)

        vm.logger.info(f"Retrieving file from VM '{vm}': {self.remote_path} to {local_path}")

        vm.get_file(self.remote_path, local_path)

class PutFile(TestStep):
    def __init__(self, local_path: str, remote_path: str):
        super().__init__()

        self.local_path = local_path
        self.remote_path = remote_path

    def run(self, vm: Vm, test_config: TestConfig):
        """
        Copy a file to the specified VM.

        :param vm: The VM to which to copy the file.
        """

        vm.logger.info(f"Copying file to VM '{vm}': {self.local_path} to {self.remote_path}")

        vm.put_file(self.local_path, self.remote_path)

class Sleep(TestStep):
    def __init__(self, duration: int):
        super().__init__()

        self.duration = duration  # Duration in seconds
    
    def run(self, vm: Vm, test_config: TestConfig):
        """
        Sleep for the specified duration.

        :param vm: The VM (not used in this step).
        """

        vm.logger.info(f"Sleeping for {self.duration} seconds")

        time.sleep(self.duration)
