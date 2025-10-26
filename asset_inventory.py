import pandas as pd

# Sample data for MTAC assets (customize with your interviews)
data = {
    'Asset Name': ['Student Database Server', 'ICT Training Laptops (10 units)', 'Wi-Fi Router', 'Email Server (Google Workspace)', 'Online Portal (Custom Web App)'],
    'Type': ['Hardware', 'Hardware', 'Hardware', 'Software', 'Software'],
    'Owner': ['ICT Team', 'ICT Team', 'Admin', 'All Staff', 'Students/Faculty'],
    'Sensitive Data?': ['Yes (Enrollment Records)', 'Yes (Project Files)', 'No', 'Yes (Emails)', 'Yes (Logins)'],
    'MFA Enabled?': ['No', 'Partial', 'N/A', 'Yes', 'No'],
    'Risk if Lost': ['High (Data Breach)', 'Medium (Loss of Productivity)', 'Low', 'High (Data Breach)', 'Medium (Unauthorized Access)']
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('mtac_assets.csv', index=False)

# Basic analysis: Identify high-risk assets (sensitive data but MFA not fully enabled)
high_risk = df[(df['Sensitive Data?'] != 'No') & (df['MFA Enabled?'].isin(['No', 'Partial']))]
print("High-Risk Assets (Sensitive Data without Full MFA):")
print(high_risk[['Asset Name', 'Sensitive Data?', 'MFA Enabled?', 'Risk if Lost']])

# Display the full inventory
print("\nFull Asset Inventory:")
print(df)

# Export df for use in dashboard.py
