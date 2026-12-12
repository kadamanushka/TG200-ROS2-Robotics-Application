def set_bit(value, bit_offset, state):
    if not isinstance(value, int) or value < 0:
        raise ValueError("value must be a non-negative integer")

    if not isinstance(bit_offset, int) or bit_offset < 0:
        raise ValueError("bit_offset must be a non-negative integer")

    if type(state) is not bool:
        raise TypeError("state must be a boolean")

    mask = 1 << bit_offset

    if state:
        return value | mask

    return value & ~mask


def get_bit(value, bit_offset):
    if not isinstance(value, int) or value < 0:
        raise ValueError("value must be a non-negative integer")

    if not isinstance(bit_offset, int) or bit_offset < 0:
        raise ValueError("bit_offset must be a non-negative integer")

    return bool((value >> bit_offset) & 1)


def encode_process_data(values, definition):
    if not isinstance(values, dict):
        raise TypeError("values must be a dictionary")

    items = definition["items"]
    unknown = set(values) - set(items)

    if unknown:
        raise ValueError(f"Unknown process-data names: {unknown}")

    result = 0

    for name, item in items.items():
        state = values.get(name, False)

        if type(state) is not bool:
            raise TypeError(f"{name} must be a boolean")

        result = set_bit(result, item["bit_offset"], state)

    return result


def decode_process_data(raw_value, definition):
    if not isinstance(raw_value, int) or isinstance(raw_value, bool):
        raise TypeError("raw_value must be an integer")

    byte_length = definition["byte_length"]
    max_value = (1 << (byte_length * 8)) - 1

    if raw_value < 0 or raw_value > max_value:
        raise ValueError("Raw process data is outside the valid range")

    decoded = {}

    for name, item in definition["items"].items():
        decoded[name] = get_bit(
            raw_value,
            item["bit_offset"]
        )

    return decoded


def encode_output(commands, iodd_config):
    return encode_process_data(
        commands,
        iodd_config["process_data_output"]
    )


def decode_input(raw_value, iodd_config):
    return decode_process_data(
        raw_value,
        iodd_config["process_data_input"]
    )
