import re
import pandas as pd

def validate_pan_format(pan_number: str) -> bool:
    """
    Validate Indian PAN card format: [5 uppercase letters][4 digits][1 uppercase letter]
    Example: ABCDE1234F
    """
    pattern = r'^[A-Z]{5}\d{4}[A-Z]$'
    return bool(re.match(pattern, pan_number))

def clean_and_validate_data(data: pd.DataFrame, pan_column: str) -> pd.DataFrame:
    """
    Clean PAN data and perform validation
    Args:
        data: Input DataFrame
        pan_column: Name of column containing PAN numbers
    Returns:
        DataFrame with cleaned PANs and validation results
    """
    # Create copy to avoid modifying original data
    df = data.copy()
    
    # Data cleaning steps
    df[pan_column] = (
        df[pan_column]
        .astype(str)                  # Ensure string type
        .str.strip()                   # Remove leading/trailing spaces
        .str.upper()                   # Convert to uppercase
        .replace(r'^\s*$', pd.NA, regex=True)  # Replace empty strings with NaN
    )
    
    # Perform validation
    df['is_valid'] = df[pan_column].apply(
        lambda x: validate_pan_format(x) if pd.notna(x) else False
    )
    
    return df