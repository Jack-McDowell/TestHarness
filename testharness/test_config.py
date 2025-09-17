import json
import os

from .vm import Vm
from .environment_config import EnvironmentConfig
from .test_step import TestStep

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

            vm.setup(self)

    def get_output_path_for(self, vm: Vm, filename: str) -> str:
        filename = os.path.basename(filename)  # Sanitize filename
        return f"{self.output_dir}/{vm.name}/{filename}"
   