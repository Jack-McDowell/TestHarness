import subprocess

from . import VmProvider

class HyperVProvider(VmProvider):
    def restore_snapshot(self, vm, snapshot_name):
        """
        Restore a Hyper-V VM to a specified snapshot.

        :param vm: The name of the VM.
        :param snapshot_name: The name of the snapshot to restore.
        """

        # Command to restore the snapshot
        command = [
            "powershell",
            "-Command",
            f"Restore-VMSnapshot -VMName '{vm}' -Name '{snapshot_name}' -Confirm:$false"
        ]

        subprocess.run(command, check=True)

    def reboot_vm(self, vm):
        """
        Reboot a Hyper-V VM.

        :param vm: The name of the VM.
        """

        command = [
            "powershell",
            "-Command",
            f"Restart-VM -Name '{vm}' -Force"
        ]

        subprocess.run(command, check=True)
        
    def start_vm(self, vm):
        """
        Start a Hyper-V VM.

        :param vm: The name of the VM.
        """

        # Command to start the VM
        command = [
            "powershell",
            "-Command",
            f"Start-VM -Name '{vm}'"
        ]

        subprocess.run(command, check=True)

    def stop_vm(self, vm):
        """
        Stop a Hyper-V VM.

        :param vm: The name of the VM.
        """

        command = [
            "powershell",
            "-Command",
            f"Stop-VM -Name '{vm}' -Force"
        ]

        subprocess.run(command, check=True)
    
    def get_vm_ip(self, vm):
        """
        Get the IP address of a Hyper-V VM.

        :param vm: The name of the VM.
        :return: The IP address of the VM or None if not found.
        """

        # Command to get the IP address
        command = [
            "powershell",
            "-Command",
            f"(Get-VMNetworkAdapter -VMName '{vm}').IPAddresses"
        ]

        result = subprocess.run(command, capture_output=True, text=True, check=True)
        ip_addresses = result.stdout.strip().splitlines()
        ip_addresses = [ip for ip in ip_addresses if ip and not ip.startswith("fe80")]

        if ip_addresses:
            return ip_addresses[0]
        else:
            raise RuntimeError(f"No valid IP addresses found for VM '{vm}'.")
