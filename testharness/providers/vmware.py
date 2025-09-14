import subprocess

from . import VmProvider

class VMWareProvider(VmProvider):
    def restore_snapshot(self, vm, snapshot_name):
        """
        Restore a VMWare Workshation VM to a specified snapshot.

        :param vm: The name of the VM.
        :param snapshot_name: The name of the snapshot to restore.
        """

        # Command to restore the snapshot
        command = ["vmrun", "revertToSnapshot", vm, snapshot_name]
        subprocess.run(command, check=True)

    def reboot_vm(self, vm):
        """
        Reboot a VMWare Workstation VM.

        :param vm: The name of the VM.
        """

        # Command to reboot the VM
        command = ["vmrun", "reset", vm, "hard"]
        subprocess.run(command, check=True)

    def start_vm(self, vm):
        """
        Start a VMWare Workstation VM.

        :param vm: The name of the VM.
        """

        # Command to start the VM
        command = ["vmrun", "start", vm, "nogui"]
        subprocess.run(command, check=True)

    def stop_vm(self, vm):
        """
        Stop a VMWare Workstation VM.

        :param vm: The name of the VM.
        """

        command = ["vmrun", "stop", vm, "hard"]

        subprocess.run(command, check=True)

    def get_vm_ip(self, vm):
        """
        Get the IP address of a VMWare Workstation VM.

        :param vm: The name of the VM.
        :return: The IP address of the VM or None if not found.
        """
        
        # Command to get the IP address
        command = ["vmrun", "getGuestIPAddress", vm, "-wait"]

        result = subprocess.run(command, check=True, capture_output=True, text=True)

        return result.stdout.strip()