class VmProvider:
    def restore_snapshot(self, vm, snapshot_name):
        raise NotImplementedError
    def reboot_vm(self, vm):
        raise NotImplementedError
    def start_vm(self, vm):
        raise NotImplementedError
    def stop_vm(self, vm):
        raise NotImplementedError
    def get_vm_ip(self, vm):
        raise NotImplementedError
    def get_provider_context(self, vm_json):
        raise NotImplementedError
    def run_command(self, vm, command, timeout=60):
        raise NotImplementedError
    def copy_file_to_vm(self, vm, local_path: str, remote_path: str):
        raise NotImplementedError
    def copy_file_from_vm(self, vm, remote_path: str, local_path: str):
        raise NotImplementedError
    def is_online(self, vm):
        raise NotImplementedError

from .hyperv import HyperVProvider
from .vmware import VMWareProvider
