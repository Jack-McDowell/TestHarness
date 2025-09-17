import json
import os

from .vm import Vm
from .providers import VmProvider, HyperVProvider, VMWareProvider

def get_provider_class(name: str):
    if name.lower() == "hyperv":
        return HyperVProvider
    elif name.lower() == "vmware":
        return VMWareProvider
    else:
        raise ValueError(f"Unknown provider: {name}")

class EnvironmentConfig:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            config_data: dict = json.load(f)

        self.providers: dict[str, VmProvider] = {}
        self.vms: dict[str, Vm] = {}

        for provider_data in config_data["providers"]:
            provider_name = provider_data["name"]
            provider_class = get_provider_class(provider_name)
            provider = provider_class(provider_data)
            self.providers[provider_name] = provider

        for vm_data in config_data.get("vms", []):
            vm = Vm(
                vm_json = vm_data
            )

            self.vms[vm.name] = vm

        self.max_threads = config_data.get("max_threads", 2)

    def get_vm(self, name: str) -> Vm:
        return self.vms[name]
    
    def get_provider(self, name: str) -> VmProvider:
        return self.providers[name]
