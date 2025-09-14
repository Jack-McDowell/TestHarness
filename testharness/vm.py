import wmi
import pythoncom
import time
import shutil
from datetime import datetime, timedelta
import subprocess
import platform
import logging
import os

from .providers import VmProvider
from .config import EnvironmentConfig, TestConfig

class Vm:
    def __init__(self, config: TestConfig, name: str, provider: VmProvider, username: str, password: str, clean_snap: str):
        self.name: str = name
        self.ip: str = provider.get_vm_ip(name)
        self.provider: VmProvider = provider
        self.username: str = username
        self.password: str = password
        self.clean_snap: str = clean_snap
        self.config: EnvironmentConfig = config.environment

        # Setup per-VM logger
        handler = logging.FileHandler(
            config.get_output_path_for(self, "test.log"), 
            encoding="utf-8")
        handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
        
        self.logger = logging.getLogger(f"VmLogger.{self.name}")
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(handler)
    
    def __str__(self):
        return f"Vm(name={self.name}, ip={self.ip})"
    
    def __repr__(self):
        return f"Vm(name={self.name}, ip={self.ip})"
    
    def reboot(self):
        self.logger.info(f"Rebooting VM")
        self.provider.reboot_vm(self.name)

    def start(self):
        self.logger.info(f"Starting VM")
        self.provider.start_vm(self.name)

    def stop(self):
        self.logger.info(f"Stopping VM")
        self.provider.stop_vm(self.name)

    def revert(self):
        self.logger.info(f"Reverting VM to snapshot '{self.clean_snap}'")
        self.provider.restore_snapshot(self.name, self.clean_snap)

    def run_command(self, command: str, timeout: int = 60):
        """
        Run a command on the VM over WMI.

        :param command: The command to run on the VM.
        :param timeout: The maximum time to wait for the command to complete, in seconds.
        """

        try:
            # Initialize COM for the current thread
            pythoncom.CoInitialize()

            # Connect to the WMI service on the remote machine
            c = wmi.WMI(computer=self.ip, user=self.username, password=self.password)

            # Execute the command
            process_id, result = c.Win32_Process.Create(CommandLine=command)

            if result == 0:
                self.logger.info(f"Successfully executed command. Process ID: {process_id}")
            else:
                self.logger.error(f"Failed to execute command. Error code: {result}")
                
            now = datetime.now()
            end_time = now + timedelta(seconds=timeout)

            # Await command completion
            # Wait for the process to complete
            for proc in c.Win32_Process(ProcessId=process_id):
                while datetime.now() < end_time:
                    proc.Refresh_()

                    if proc.ExecutionState is None or proc.ExecutionState == 0:
                        break

                    time.sleep(1)

                else:
                    self.logger.warning(f"Command `{command}` timed out after {timeout} seconds.")
                    return
                
                break

            self.logger.info(f"Command `{command}` has completed.")
            
        except Exception as e:
            self.logger.error(f"An error occurred while executing command: {e}")
        finally:
            # Uninitialize COM for the current thread
            pythoncom.CoUninitialize()

    def put_file(self, local_path: str, remote_path: str):
        """
        Copy a file to the given VM over SMB.

        :param local_path: The local path of the file to copy.
        :param remote_path: The remote path where the file should be copied.
        """

        try:
            # Initialize COM for the current thread
            pythoncom.CoInitialize()

            # Connect to the WMI service on the remote machine. While we don't use WMI to copy the 
            # file, we do need to authenticate with the remote machine first.
            c = wmi.WMI(computer=self.ip, user=self.username, password=self.password)

            # Use the Win32_Share class to copy the file
            share = c.Win32_Share(Name="C$", Path="C:\\", Type=0)[0]

            if share is None:
                self.logger.error("Failed to access administrative share.")
                return

            # Construct the full remote path
            full_remote_path = f"\\\\{self.ip}\\C$\\{remote_path.lstrip('C:\\')}"

            # Copy the file
            shutil.copy(local_path, full_remote_path)

            self.logger.info(f"Successfully copied file {local_path} to VM.")

        except Exception as e:
            self.logger.error(f"An error occurred while copying file: {e}")
            
        finally:
            # Uninitialize COM for the current thread
            pythoncom.CoUninitialize()

    def get_file(self, remote_path: str, local_path: str):
        """
        Copy a file from the given VM over SMB.

        :param remote_path: The remote path of the file to be copied.
        :param local_path: The local path to receive the file.
        """

        try:
            # Initialize COM for the current thread
            pythoncom.CoInitialize()

            # Connect to the WMI service on the remote machine. While we don't use WMI to copy the 
            # file, we do need to authenticate with the remote machine first.
            c = wmi.WMI(computer=self.ip, user=self.username, password=self.password)

            # Use the Win32_Share class to copy the file
            share = c.Win32_Share(Name="C$", Path="C:\\", Type=0)[0]

            if share is None:
                self.logger.error("Failed to access administrative share.")
                return

            # Construct the full remote path
            full_remote_path = f"\\\\{self.ip}\\C$\\{remote_path.lstrip('C:\\')}"

            # Copy the file
            shutil.copy(full_remote_path, local_path)

            self.logger.info(f"Successfully copied {remote_path} from VM.")

        except Exception as e:
            self.logger.error(f"An error occurred while copying file from VM: {e}")

        finally:
            # Uninitialize COM for the current thread
            pythoncom.CoUninitialize()

    def check_online(self):
        """
        Check if the VM is online by attempting to ping it.

        :return: True if the VM is online, False otherwise.
        """

        try:
            # Determine the platform-specific ping parameters
            param = "-n" if platform.system().lower() == "windows" else "-c"
            timeout_param = "-w" if platform.system().lower() == "windows" else "-W"
            timeout = "1000" if platform.system().lower() == "windows" else "1"

            response = subprocess.run(
                ["ping", param, "1", timeout_param, timeout, self.ip],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)
            
            self.logger.info(f"Ping returned code {response.returncode}")

            return response.returncode == 0
        
        except Exception as e:
            self.logger.error(f"Error pinging VM: {e}")
            
            return False
    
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