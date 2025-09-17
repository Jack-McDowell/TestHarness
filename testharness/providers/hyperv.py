import subprocess

from . import VmProvider

class HyperVProvider(VmProvider):
    def __init__(self, provider_data: dict[str, str]):
        pass

    def get_provider_context(self, vm_json):
        return None

    def restore_snapshot(self, vm, snapshot_name):
        """
        Restore a Hyper-V VM to a specified snapshot.

        :param vm: The VM.
        :param snapshot_name: The name of the snapshot to restore.
        """

        if "'" in vm.name or "'" in snapshot_name:
            raise ValueError("Single quotes are not allowed in VM names or snapshot names for Hyper-V providers.")

        # Command to restore the snapshot
        command = [
            "powershell",
            "-Command",
            f"Restore-VMSnapshot -VMName '{vm.name}' -Name '{snapshot_name}' -Confirm:$false"
        ]

        subprocess.run(command, check=True)

    def reboot_vm(self, vm):
        """
        Reboot a Hyper-V VM.

        :param vm: The VM.
        """

        if "'" in vm.name:
            raise ValueError("Single quotes are not allowed in VM names for Hyper-V providers.")

        command = [
            "powershell",
            "-Command",
            f"Restart-VM -Name '{vm.name}' -Force"
        ]

        subprocess.run(command, check=True)
        
    def start_vm(self, vm):
        """
        Start a Hyper-V VM.

        :param vm: The VM.
        """

        if "'" in vm.name:
            raise ValueError("Single quotes are not allowed in VM names for Hyper-V providers.")

        # Command to start the VM
        command = [
            "powershell",
            "-Command",
            f"Start-VM -Name '{vm.name}'"
        ]

        subprocess.run(command, check=True)

    def stop_vm(self, vm):
        """
        Stop a Hyper-V VM.

        :param vm: The VM.
        """

        if "'" in vm.name:
            raise ValueError("Single quotes are not allowed in VM names for Hyper-V providers.")

        command = [
            "powershell",
            "-Command",
            f"Stop-VM -Name '{vm.name}' -Force"
        ]

        subprocess.run(command, check=True)
    
    def get_vm_ip(self, vm):
        """
        Get the IP address of a Hyper-V VM.

        :param vm: The VM.
        :return: The IP address of the VM or None if not found.
        """

        if "'" in vm.name:
            raise ValueError("Single quotes are not allowed in VM names for Hyper-V providers.")

        # Command to get the IP address
        command = [
            "powershell",
            "-Command",
            f"(Get-VMNetworkAdapter -VMName '{vm.name}').IPAddresses"
        ]

        result = subprocess.run(command, capture_output=True, text=True, check=True)
        ip_addresses = result.stdout.strip().splitlines()
        ip_addresses = [ip for ip in ip_addresses if ip and not ip.startswith("fe80")]

        if ip_addresses:
            return ip_addresses[0]
        else:
            raise RuntimeError(f"No valid IP addresses found for VM '{vm.name}'.")

    def run_command(self, vm, command, timeout=60):
        """
        Run a command on the Hyper-V VM using PowerShell Direct.

        :param vm: The VM.
        :param command: The command to run on the VM.
        :param timeout: The timeout for the command in seconds.
        """

        if "}}" in command or "'" in vm.name:
            raise ValueError("Invalid token in command or VM name.")

        ps_command = [
            "powershell",
            "-Command",
            f"Invoke-Command -VMName '{vm.name}' -ScriptBlock {{ {command} }} -ErrorAction Stop"
        ]

        subprocess.run(ps_command, check=True, timeout=timeout)

    def copy_file_to_vm(self, vm, local_path: str, remote_path: str):
        """
        Copy a file to the Hyper-V VM using PowerShell Direct.

        :param vm: The VM.
        :param local_path: The local file path to copy from.
        :param remote_path: The remote file path to copy to.
        """
    
        if "'" in remote_path or "'" in local_path or "'" in vm.name:
            raise ValueError("Single quotes are not allowed in paths or VM names for Hyper-V providers.")

        ps_command = [
            "powershell",
            "-Command",
            f"Copy-Item -Path '{local_path}' -Destination '{remote_path}' -ToSession (New-PSSession -VMName '{vm.name}') -ErrorAction Stop"
        ]

        subprocess.run(ps_command, check=True)

    def copy_file_from_vm(self, vm, remote_path: str, local_path: str):
        """
        Copy a file from the Hyper-V VM using PowerShell Direct.

        :param vm: The VM.
        :param remote_path: The remote file path to copy from.
        :param local_path: The local file path to copy to.
        """

        if "'" in remote_path or "'" in local_path or "'" in vm.name:
            raise ValueError("Single quotes are not allowed in paths or VM names for Hyper-V providers.")

        ps_command = [
            "powershell",
            "-Command",
            f"Copy-Item -Path '{remote_path}' -Destination '{local_path}' -FromSession (New-PSSession -VMName '{vm.name}') -ErrorAction Stop"
        ]

        subprocess.run(ps_command, check=True)

    def is_online(self, vm):
        """
        Check if the Hyper-V VM is running.

        :param vm: The VM.
        :return: True if the VM is running, False otherwise.
        """

        try:
            self.run_command(vm, "cmd.exe /c echo VM is online", timeout=10)
            return True
        except:
            return False
