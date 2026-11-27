import datetime
import math
from typing import Optional

def toString(s, defaultVal: Optional[str] = ''):
    if (not isinstance(s, str)) and math.isnan(s):
        s = defaultVal
    return s

def toNumber(s: Optional[str], precision: int = 2, defaultVal: Optional[float] = 0.0) -> float:
    try:
        if not s:
            return defaultVal
        s = s.replace(',', '')
        return float(format(float(s), '.' + str(precision) + 'f'))
    except Exception as e:
        print('[ERROR] ' + str(e))
        return defaultVal

# NaN and inf are still floats, so reject them explicitly to keep them out of the numeric columns
def isValidNumber(value) -> bool:
    return isinstance(value, float) and math.isfinite(value)

# parse a price from api data, return None when it is missing, not a number, NaN/inf or not positive
def toPrice(value) -> Optional[float]:
    try:
        if value is None:
            return None
        if isinstance(value, str):
            value = value.replace(',', '').strip()
            if not value:
                return None
        price = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(price) or price <= 0:
        return None
    return price

def toDateStr(year: int, month: int, day: int, appender = ''):
    s = str(year)
    s += appender
    if month < 10:
        s += '0'
    s += str(month)
    s += appender
    if day < 10:
        s += '0'
    s += str(day)
    return s

def convertDateToStr(date: datetime) -> str:
    return date.strftime("%Y/%m/%d")
