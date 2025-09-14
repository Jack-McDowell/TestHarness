import json
import os

from .vm import Vm
from .providers import VmProvider
from .test_step import TestStep

class EnvironmentConfig:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            config_data: dict = json.load(f)

        self.vms: dict[str, Vm] = {}

        for vm_data in config_data.get("vms", []):
            vm = Vm(
                config = self,
                name = vm_data["name"],
                provider = VmProvider.get_by_name(vm_data["provider"]),
                username = vm_data["username"],
                password = vm_data["password"],
                clean_snap = vm_data["clean_snapshot_name"]
            )

            self.vms[vm.name] = vm

        self.max_threads = config_data.get("max_threads", 2)

    def get_vm(self, name: str) -> Vm:
        return self.vms[name]

class TestConfig:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            config_data = json.load(f)

        self.environment: EnvironmentConfig = EnvironmentConfig(config_data["environment_config"])
        self.test_steps: list[TestStep] = [TestStep.from_json(step) for step in config_data.get("test_steps", [])]
        self.output_dir = config_data.get("output_dir", "output")

        for vm in self.environment.vms.values():
            vm_output_dir = f"{self.output_dir}/{vm.name}"
            os.makedirs(vm_output_dir, exist_ok=True)

    def get_output_path_for(self, vm: Vm, filename: str) -> str:
        return f"{self.output_dir}/{vm.name}/{filename}"
