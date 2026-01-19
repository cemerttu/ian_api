"""
Session filter module - checks if current time is within allowed trading session.
"""
from datetime import datetime

def session_allowed():
    """
    Check if current time is within allowed trading session.
    Returns True if trading is allowed, False otherwise.
    """
    current_hour = datetime.now().hour
    
    # Example: Allow trading between 8 AM and 5 PM
    if 8 <= current_hour < 17:
        return True
    return False
