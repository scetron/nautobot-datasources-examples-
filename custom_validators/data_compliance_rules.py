"""Nautobot Custom Validator for Device Naming based on Device Type"""

import re

from nautobot_data_validation_engine.custom_validators import DataComplianceRule, ComplianceError, CustomValidatorIterator


class DeviceName(DataComplianceRule):
    model = "dcim.device" # Ex: 'dcim.device'
    enforce = True # True/False enforce flag

    DEVICE_TYPE_NAME_PATTERNS = {
        "Cisco 9300": r"^C9300-\d{2,}",
        "Juniper EX4300": r"^EX4300-\w+",
        # Add more mappings here
    }

    DEVICE_TYPE_NAME_MESSAGES = {
        "Cisco 9300": "Name must start with 9300-## (replace ## with digits 0-9)",
        "Juniper EX4300": "Name must start with EX4300-",
    }

    def audit_device_name(self):
        # Your logic to determine if this function has succeeded or failed
        device_name = self.context["object"].name
        device_manufacturer = self.context["object"].device_type.manufacturer.name
        device_model = self.context["object"].device_type.model

        pattern = self.DEVICE_TYPE_NAME_PATTERNS.get(f"{device_manufacturer} {device_model}")
        if pattern:
            if not re.match(pattern, device_name):
                raise ComplianceError({"name": self.DEVICE_TYPE_NAME_MESSAGES[f"{device_manufacturer} {device_model}"]})


    def audit(self):
        messages = {}
        for fn in [self.audit_device_name]: # Add audit functions here
            try:
                fn()
            except ComplianceError as ex:
                messages.update(ex.message_dict)
        if messages:
            raise ComplianceError(messages)