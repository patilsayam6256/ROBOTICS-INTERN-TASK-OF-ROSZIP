#!/usr/bin/env python3
"""
ROS Code Checker - Validates ROS/ROS2 code for syntax, structure, and safety.
"""

import os
import sys
import json
import zipfile
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
import xml.etree.ElementTree as ET

class ROSCodeChecker:
    def __init__(self, zip_path: str):
        self.zip_path = zip_path
        self.extract_dir = "extracted_ros_package"
        self.errors = []
        self.warnings = []
        self.info = []
        self.report = {}

    def extract_package(self) -> bool:
        """Extract ZIP file and return extraction status."""
        try:
            if os.path.exists(self.extract_dir):
                import shutil
                shutil.rmtree(self.extract_dir)

            with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.extract_dir)
            self.info.append(f"✓ Successfully extracted: {self.zip_path}")
            return True
        except Exception as e:
            self.errors.append(f"✗ Failed to extract ZIP: {str(e)}")
            return False

    def check_ros_structure(self) -> bool:
        """Check if ROS package structure is valid."""
        # Find package.xml
        package_xml_found = False
        setup_py_found = False

        for root, dirs, files in os.walk(self.extract_dir):
            if 'package.xml' in files:
                package_xml_found = True
                self.info.append("✓ Found package.xml")
                try:
                    tree = ET.parse(os.path.join(root, 'package.xml'))
                    root_elem = tree.getroot()
                    pkg_name = root_elem.findtext('name')
                    self.info.append(f"  Package name: {pkg_name}")
                except Exception as e:
                    self.warnings.append(f"⚠ package.xml parsing error: {str(e)}")

            if 'setup.py' in files:
                setup_py_found = True
                self.info.append("✓ Found setup.py")

            if 'CMakeLists.txt' in files:
                self.info.append("✓ Found CMakeLists.txt")

        if not package_xml_found:
            self.errors.append("✗ package.xml not found - not a valid ROS package")
            return False

        self.info.append("✓ ROS package structure is valid")
        return True

    def check_python_syntax(self) -> None:
        """Check Python files for syntax errors using AST."""
        import ast

        for root, dirs, files in os.walk(self.extract_dir):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            code = f.read()
                        ast.parse(code)
                        self.info.append(f"✓ {filepath}: Python syntax OK")
                    except SyntaxError as e:
                        self.errors.append(f"✗ {filepath}: Syntax error at line {e.lineno}: {e.msg}")
                    except Exception as e:
                        self.warnings.append(f"⚠ {filepath}: Could not parse: {str(e)}")

    def check_ros_imports_and_nodes(self) -> None:
        """Check for ROS imports and node initialization."""
        import re

        for root, dirs, files in os.walk(self.extract_dir):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            content = f.read()

                        # Check for ROS imports
                        if 'rospy' in content or 'rclpy' in content:
                            self.info.append(f"✓ {filepath}: ROS import detected")

                            # Check for node initialization
                            if 'rospy.init_node' in content or 'rclpy.init' in content:
                                self.info.append(f"  ✓ Node initialization found")
                            else:
                                self.warnings.append(f"  ⚠ {filepath}: No node initialization found")

                            # Check for publishers/subscribers
                            pub_count = len(re.findall(r'rospy\.Publisher|rclpy.*Publisher', content))
                            sub_count = len(re.findall(r'rospy\.Subscriber|rclpy.*Subscription', content))

                            if pub_count > 0:
                                self.info.append(f"  ✓ Found {pub_count} publisher(s)")
                            if sub_count > 0:
                                self.info.append(f"  ✓ Found {sub_count} subscriber(s)")

                    except Exception as e:
                        self.warnings.append(f"⚠ Error reading {filepath}: {str(e)}")

    def check_motion_safety(self) -> None:
        """Basic motion safety heuristics."""
        import re

        for root, dirs, files in os.walk(self.extract_dir):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            content = f.read()

                        # Check for sleep/rate commands
                        if 'rospy.sleep' in content or 'time.sleep' in content or 'rate.sleep' in content:
                            self.info.append(f"✓ {filepath}: Sleep/rate control found")
                        else:
                            if 'while' in content or 'for' in content:
                                self.warnings.append(f"⚠ {filepath}: Loop detected without explicit sleep (check for rate limiting)")

                        # Check for joint value bounds (simple regex)
                        joint_values = re.findall(r'[-+]?\d*\.?\d+', content)
                        if joint_values:
                            for val in joint_values[:5]:  # Check first 5 numeric values
                                try:
                                    num = float(val)
                                    if num > 6.28 or num < -6.28:  # >2π radians
                                        self.warnings.append(f"⚠ {filepath}: Potential unsafe joint value detected: {num} rad")
                                except:
                                    pass

                        self.info.append(f"✓ {filepath}: Motion safety check completed")

                    except Exception as e:
                        self.warnings.append(f"⚠ Error checking safety in {filepath}: {str(e)}")

    def generate_reports(self) -> Tuple[str, Dict]:
        """Generate text and JSON reports."""
        text_report = "="*60 + "\n"
        text_report += "ROS CODE CHECKER REPORT\n"
        text_report += "="*60 + "\n\n"

        text_report += "ERRORS:\n"
        if self.errors:
            for error in self.errors:
                text_report += f"  {error}\n"
        else:
            text_report += "  None\n"

        text_report += "\nWARNINGS:\n"
        if self.warnings:
            for warning in self.warnings:
                text_report += f"  {warning}\n"
        else:
            text_report += "  None\n"

        text_report += "\nINFO:\n"
        for info in self.info:
            text_report += f"  {info}\n"

        text_report += "\n" + "="*60 + "\n"
        text_report += f"STATUS: {'✓ PASS' if not self.errors else '✗ FAIL'}\n"
        text_report += "="*60 + "\n"

        json_report = {
            "status": "PASS" if not self.errors else "FAIL",
            "errors": self.errors,
            "warnings": self.warnings,
            "info": self.info,
            "can_simulate": len(self.errors) == 0
        }

        return text_report, json_report

    def run_checks(self) -> Tuple[str, Dict]:
        """Run all checks and return reports."""
        if not self.extract_package():
            text_report, json_report = self.generate_reports()
            return text_report, json_report

        self.check_ros_structure()
        self.check_python_syntax()
        self.check_ros_imports_and_nodes()
        self.check_motion_safety()

        return self.generate_reports()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python code_checker.py <path_to_ros_package.zip>")
        sys.exit(1)

    zip_file = sys.argv[1]
    checker = ROSCodeChecker(zip_file)
    text_report, json_report = checker.run_checks()

    print(text_report)

    with open("check_report.json", "w") as f:
        json.dump(json_report, f, indent=2)

    with open("check_report.txt", "w") as f:
        f.write(text_report)

    sys.exit(0 if json_report["status"] == "PASS" else 1)
