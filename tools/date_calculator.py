from datetime import datetime
import logging

logger = logging.getLogger("smart_analyst.tools.date_calculator")

def get_system_time() -> str:
    """
    Returns the current system date and time. Use this to determine relative dates.
    """
    now = datetime.now()
    logger.info(f"Checking current time: {now}")
    return now.strftime("%Y-%m-%d %H:%M:%S")

def calculate_expression(expression: str) -> str:
    """
    Safely evaluates simple mathematical expressions for analysis comparison.
    """
    logger.info(f"Evaluating math expression: '{expression}'")
    try:
        # Strict character set restriction for safety
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in mathematical expression."
            
        # Evaluate safely using a limited scope
        result = eval(expression, {"__builtins__": None}, {})
        return str(result)
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"
