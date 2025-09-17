import time
from datetime import datetime, timedelta
import logging

from .providers import VmProvider

class Vm:
    def __init__(self, vm_json: dict[str, str]):
        self.name: str = vm_json["name"]
        self.username: str = vm_json["username"]
        self.password: str = vm_json["password"]
        self.clean_snap: str = vm_json["clean_snapshot_name"]
        self.vm_json: dict[str, str] = vm_json

    def setup(self, config):
        self.config = config
        self.provider: VmProvider = config.environment.get_provider(self.vm_json["provider"])
        self.provider_ctx = self.provider.get_provider_context(self.vm_json)

        # Setup per-VM logger
        handler = logging.FileHandler(
            config.get_output_path_for(self, "test.log"), 
            encoding="utf-8")
        handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
        
        self.logger = logging.getLogger(f"VmLogger.{self.name}")
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(handler)

        if not self.check_online():
            self.reboot()
            self.wait_for_online(300, False)

        self.ip: str = self.provider.get_vm_ip(self)
    
    def __str__(self):
        return f"Vm(name={self.name}, ip={self.ip})"
    
    def __repr__(self):
        return f"Vm(name={self.name}, ip={self.ip})"
    
    def reboot(self):
        self.logger.info(f"Rebooting VM")
        self.provider.reboot_vm(self)

    def start(self):
        self.logger.info(f"Starting VM")
        self.provider.start_vm(self)

    def stop(self):
        self.logger.info(f"Stopping VM")
        self.provider.stop_vm(self)

    def revert(self):
        self.logger.info(f"Reverting VM to snapshot '{self.clean_snap}'")
        self.provider.restore_snapshot(self, self.clean_snap)

    def run_command(self, command: list[str], timeout: int = 60):
        self.logger.info(f"Running command on VM: {command} (timeout={timeout}s)")

        self.provider.run_command(self, command, timeout=timeout)

    def get_file(self, remote_path: str, local_path: str):
        self.logger.info(f"Retrieving file '{remote_path}' from VM (saved to {local_path})")
        self.provider.copy_file_from_vm(self, remote_path, local_path)

    def put_file(self, local_path: str, remote_path: str):
        self.logger.info(f"Copying file '{local_path}' to VM at '{remote_path}'")
        self.provider.copy_file_to_vm(self, local_path, remote_path)

    def check_online(self):
        """
        Check if the VM is online by attempting to ping it.

        :return: True if the VM is online, False otherwise.
        """

        self.logger.info(f"Checking if VM is online.")
        return self.provider.is_online(self)
    
    def wait_for_online(self, timeout: int = 300, may_reboot: bool = True):
        """
        Wait for the VM to become online, checking periodically until the timeout is reached.

        :param timeout: The maximum time to wait for the VM to become online, in seconds.
        :return: True if the VM became online within the timeout, False otherwise.
        """

        end_time = datetime.now() + timedelta(seconds=timeout)

        while datetime.now() < end_time:
            if self.check_online():
                self.logger.info("VM is now online.")
                break
            
            time.sleep(5)

        else:
            self.logger.warning(f"Timed out waiting for VM to become online after {timeout} seconds.")
            if may_reboot:
                self.reboot()
                self.wait_for_online(timeout=timeout, may_reboot=False)
            else:
                raise RuntimeError("VM did not become online after reboot attempt.")
