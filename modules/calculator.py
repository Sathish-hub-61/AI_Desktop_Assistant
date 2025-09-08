import re

def safe_eval(expr: str):
    """
    Safely evaluate a mathematical expression.
    Only allows digits, operators, parentheses, decimal points, and whitespace.
    """
    if not re.match(r'^[\d\s\.\+\-\*\/\%\(\)]+$', expr):
        return "Invalid characters in expression."
    try:
        # eval is safe here due to regex filtering
        result = eval(expr, {"__builtins__": None}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {e}"

def convert_units(text: str):
    """
    Simple unit conversion for temperature (Celsius/Fahrenheit), length (m/cm/in), weight (kg/lb).
    Example inputs:
    - convert 100 celsius to fahrenheit
    - convert 5 kg to lb
    """
    text = text.lower()
    # Temperature conversion
    temp_match = re.match(r'convert\s+([-+]?\d*\.?\d+)\s*(celsius|fahrenheit|c|f)\s+to\s+(celsius|fahrenheit|c|f)', text)
    if temp_match:
        value = float(temp_match.group(1))
        from_unit = temp_match.group(2)
        to_unit = temp_match.group(3)
        if from_unit.startswith('c') and to_unit.startswith('f'):
            converted = (value * 9/5) + 32
            return f"{value} Celsius is {converted:.2f} Fahrenheit"
        elif from_unit.startswith('f') and to_unit.startswith('c'):
            converted = (value - 32) * 5/9
            return f"{value} Fahrenheit is {converted:.2f} Celsius"
        else:
            return "Unsupported temperature conversion."

    # Length conversion (meters, centimeters, inches)
    length_match = re.match(r'convert\s+([-+]?\d*\.?\d+)\s*(meters|meter|m|centimeters|centimeter|cm|inches|inch|in)\s+to\s+(meters|meter|m|centimeters|centimeter|cm|inches|inch|in)', text)
    if length_match:
        value = float(length_match.group(1))
        from_unit = length_match.group(2)
        to_unit = length_match.group(3)
        # Convert all to meters first
        def to_meters(val, unit):
            if unit in ['meters', 'meter', 'm']:
                return val
            elif unit in ['centimeters', 'centimeter', 'cm']:
                return val / 100
            elif unit in ['inches', 'inch', 'in']:
                return val * 0.0254
            else:
                return None
        meters = to_meters(value, from_unit)
        if meters is None:
            return "Unsupported length unit."
        # Convert meters to target unit
        def from_meters(val, unit):
            if unit in ['meters', 'meter', 'm']:
                return val
            elif unit in ['centimeters', 'centimeter', 'cm']:
                return val * 100
            elif unit in ['inches', 'inch', 'in']:
                return val / 0.0254
            else:
                return None
        converted = from_meters(meters, to_unit)
        if converted is None:
            return "Unsupported length unit."
        return f"{value} {from_unit} is {converted:.2f} {to_unit}"

    # Weight conversion (kg, lb)
    weight_match = re.match(r'convert\s+([-+]?\d*\.?\d+)\s*(kilograms|kilogram|kg|pounds|pound|lb|lbs)\s+to\s+(kilograms|kilogram|kg|pounds|pound|lb|lbs)', text)
    if weight_match:
        value = float(weight_match.group(1))
        from_unit = weight_match.group(2)
        to_unit = weight_match.group(3)
        def to_kg(val, unit):
            if unit in ['kilograms', 'kilogram', 'kg']:
                return val
            elif unit in ['pounds', 'pound', 'lb', 'lbs']:
                return val * 0.453592
            else:
                return None
        kg = to_kg(value, from_unit)
        if kg is None:
            return "Unsupported weight unit."
        def from_kg(val, unit):
            if unit in ['kilograms', 'kilogram', 'kg']:
                return val
            elif unit in ['pounds', 'pound', 'lb', 'lbs']:
                return val / 0.453592
            else:
                return None
        converted = from_kg(kg, to_unit)
        if converted is None:
            return "Unsupported weight unit."
        return f"{value} {from_unit} is {converted:.2f} {to_unit}"

    return "Sorry, I couldn't understand the conversion request."
