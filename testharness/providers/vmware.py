import subprocess

from . import VmProvider

class VMWareProvider(VmProvider):
    def __init__(self, provider_data: dict[str, str]):
        self.vmrun_path = provider_data["vmrun_path"]

    def get_provider_context(self, vm_json):
        return (vm_json["vmx_file"], vm_json.get("encryption_password", None))

    def restore_snapshot(self, vm, snapshot_name):
        """
        Restore a VMWare Workshation VM to a specified snapshot.

        :param vm: The VM.
        :param snapshot_name: The name of the snapshot to restore.
        """

        # Command to restore the snapshot
        vmx_path, encryption_password = vm.provider_ctx
        if encryption_password:   
            command1 = [self.vmrun_path, "-vp", encryption_password, "revertToSnapshot", vmx_path, snapshot_name]
            command2 = [self.vmrun_path, "-vp", encryption_password, "start", vmx_path]
        else:
            command1 = [self.vmrun_path, "revertToSnapshot", vmx_path, snapshot_name]
            command2 = [self.vmrun_path, "start", vmx_path]

        subprocess.run(command1, check=True)
        subprocess.run(command2, check=True)

    def reboot_vm(self, vm):
        """
        Reboot a VMWare Workstation VM.

        :param vm: The VM.
        """

        # Command to reboot the VM
        vmx_path, encryption_password = vm.provider_ctx

        if encryption_password:
            command = [self.vmrun_path, "-vp", encryption_password, "reset", vmx_path, "hard"]
        else:
            command = [self.vmrun_path, "reset", vmx_path, "hard"]

        try:
            subprocess.run(command, check=True)
        except subprocess.CalledProcessError as e:
            self.start_vm(vm)

    def start_vm(self, vm):
        """
        Start a VMWare Workstation VM.

        :param vm: The VM.
        """

        # Command to start the VM
        vmx_path, encryption_password = vm.provider_ctx

        if encryption_password:
            command = [self.vmrun_path, "-vp", encryption_password, "start", vmx_path, "nogui"]
        else:
            command = [self.vmrun_path, "start", vmx_path, "nogui"]

        subprocess.run(command, check=True)

    def stop_vm(self, vm):
        """
        Stop a VMWare Workstation VM.

        :param vm: The VM.
        """

        vmx_path, encryption_password = vm.provider_ctx
        if encryption_password:
            command = [self.vmrun_path, "-vp", encryption_password, "stop", vmx_path, "hard"]
        else:
            command = [self.vmrun_path, "stop", vmx_path, "hard"]

        subprocess.run(command, check=True)

    def get_vm_ip(self, vm):
        """
        Get the IP address of a VMWare Workstation VM.

        :param vm: The VM.
        :return: The IP address of the VM or None if not found.
        """
        
        vmx_path, encryption_password = vm.provider_ctx
        if encryption_password:
            command = [self.vmrun_path, "-vp", encryption_password, "getGuestIPAddress", vmx_path]
        else:
            command = [self.vmrun_path, "getGuestIPAddress", vmx_path]

        result = subprocess.run(command, check=True, capture_output=True, text=True)

        return result.stdout.strip()

    def run_command(self, vm, command: list[str], timeout: int = 60):
        """
        Run a command on a VMWare Workstation VM.

        :param vm: The VM.
        :param command: The command to run on the VM.
        :param timeout: The timeout in seconds for the command.
        """

        vmx_path, encryption_password = vm.provider_ctx

        if encryption_password:
            full_command = [
                self.vmrun_path, 
                "-gu", 
                vm.username,
                "-gp", 
                vm.password,
                "-vp", 
                encryption_password, 
                "runProgramInGuest", 
                vmx_path,
                command[0],
                " ".join(command[1:]) if len(command) > 1 else None
            ]
        else:
            full_command = [
                self.vmrun_path, 
                "-gu", 
                vm.username,
                "-gp", 
                vm.password,
                "runProgramInGuest", 
                vmx_path,
                command[0],
                " ".join(command[1:]) if len(command) > 1 else None
            ]

        if full_command[-1] is None:
            full_command = full_command[:-1]

        subprocess.run(full_command, check=True, timeout=timeout)

    def copy_file_to_vm(self, vm, local_path: str, remote_path: str):
        """
        Copy a file to a VMWare Workstation VM.

        :param vm: The VM.
        :param local_path: The local file path.
        :param remote_path: The destination file path on the VM.
        """

        vmx_path, encryption_password = vm.provider_ctx

        if encryption_password:
            command = [
                self.vmrun_path, 
                "-gu", 
                vm.username,
                "-gp", 
                vm.password,
                "-vp", 
                encryption_password, 
                "copyFileFromHostToGuest", 
                vmx_path, 
                local_path, 
                remote_path
            ]
        else:
            command = [
                self.vmrun_path, 
                "-gu", 
                vm.username,
                "-gp", 
                vm.password,
                "copyFileFromHostToGuest", 
                vmx_path, 
                local_path, 
                remote_path
            ]

        subprocess.run(command, check=True)

    def copy_file_from_vm(self, vm, remote_path: str, local_path: str):
        """
        Copy a file from a VMWare Workstation VM.

        :param vm: The VM.
        :param remote_path: The file path on the VM.
        :param local_path: The destination local file path.
        """

        vmx_path, encryption_password = vm.provider_ctx

        if encryption_password:
            command = [
                self.vmrun_path,
                "-gu", 
                vm.username,
                "-gp", 
                vm.password, 
                "-vp", 
                encryption_password, 
                "copyFileFromGuestToHost",
                vmx_path,
                remote_path,
                local_path
            ]
        else:
            command = [
                self.vmrun_path, 
                "-gu", 
                vm.username,
                "-gp", 
                vm.password,
                "copyFileFromGuestToHost", 
                vmx_path, 
                remote_path, 
                local_path
            ]

        vm.logger.info(f"Running command: {' '.join(command)}")
        subprocess.run(command, check=True)

    def is_online(self, vm):
        """
        Check if a VMWare Workstation VM is online.

        :param vm: The VM.
        :return: True if the VM is online, False otherwise.
        """

        try:
            ip = self.get_vm_ip(vm)
            return ip is not None and ip != ""
        except subprocess.CalledProcessError:
            return False