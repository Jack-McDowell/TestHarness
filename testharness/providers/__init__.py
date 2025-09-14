from hyperv import HyperVProvider
from vmware import VMWareProvider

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
    
    def get_by_name(name: str) -> 'VmProvider':
        if name.lower() == "hyperv":
            return HyperVProvider()
        elif name.lower() == "vmware":
            return VMWareProvider()
        else:
            raise ValueError(f"Unknown provider: {name}")