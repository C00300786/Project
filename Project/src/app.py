# Advanced Phishing Campaign Simulator
# Jamie Williamson C00300786

import flask as fk# flask web framework
import sqlite3 as sql# sqlite database
import smtplib# email sending smtp protocol
import re# regex for string pattern matching used for link rewriting
import random# random number generation for verification codes
import os# environment variables
from urllib.parse import quote, unquote# URL encoding/decoding for email addresses in tracking links
from email.mime.text import MIMEText#  for text content in emails
from email.mime.multipart import MIMEMultipart# for structured email messages
import requests# for geolocation calls
from openpyxl import Workbook# create excel files
from io import BytesIO# in-memory file handling

# Email provider configuration
# Gmail configuration
GMAIL_USER = 'ama.ozns.help@gmail.com'
GMAIL_PASSWORD = 'csfk ybnc zluh ehnt'

# Outlook configuration
OUTLOOK_USER = 'Th3IgnitionProject@outlook.com'
OUTLOOK_PASSWORD = 'nzdjhnrrtfflgfte'

# Base URL for tracking (use ngrok URL for public domain)
BASE_URL = os.getenv('BASE_URL', 'http://localhost:5000')
print(f"[STARTUP] BASE_URL set to: {BASE_URL}")

# Database setup
def setup_database():
    con = sql.connect('Phishing_Simu.db')# this creates the database's
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys = ON")#this enables foreign key use
    cur.execute("CREATE TABLE IF NOT EXISTS Users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, is_admin INTEGER DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS Campaigns (id INTEGER PRIMARY KEY, name TEXT, owner_id INTEGER, FOREIGN KEY(owner_id) REFERENCES Users(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS Email_interactions (id INTEGER PRIMARY KEY, campaign_id INTEGER, email_address TEXT, interaction_type TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS Link_interactions (id INTEGER PRIMARY KEY, campaign_id INTEGER, email_address TEXT, link_url TEXT, interaction_type TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS Device_info (id INTEGER PRIMARY KEY, campaign_id INTEGER, device_type TEXT, os TEXT, browser TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS GeoLoc (id INTEGER PRIMARY KEY, campaign_id INTEGER, ip_address TEXT, country TEXT, region TEXT, city TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS Campaign_Targets (id INTEGER PRIMARY KEY, campaign_id INTEGER, email_address TEXT, FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    cur.execute("CREATE TABLE IF NOT EXISTS Email_Templates (id INTEGER PRIMARY KEY, name TEXT UNIQUE, subject TEXT, body TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS Audit_Log (id INTEGER PRIMARY KEY, user_id INTEGER, action TEXT, campaign_id INTEGER, description TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES Users(id), FOREIGN KEY(campaign_id) REFERENCES Campaigns(id))")
    con.commit()#this applys the above to the database
    
    # Add has_seen_warning column if it doesn't exist (for Step 12 security)
    try:
        cur.execute("ALTER TABLE Users ADD COLUMN has_seen_warning INTEGER DEFAULT 0")
        con.commit()
    except:
        pass # column already exists

setup_database()#database setup end

# demo templates and admin user
def demo_templates():
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    
    # Create admin user if it doesn't exist
    cur.execute("SELECT * FROM Users WHERE username = 'pyro'")
    if not cur.fetchone():
        cur.execute("INSERT INTO Users (username, password, is_admin) VALUES (?, ?, ?)", ('pyro', 'admin', 1))
        con.commit()
    
    # Check if Amazon template already exists
    cur.execute("SELECT * FROM Email_Templates WHERE name = 'Amazon Account Verification'")
    if not cur.fetchone():
        # Generate random 6-digit verification code to look more realistic in the template (not actually used for anything)
        verification_code = random.randint(100000, 999999)
        
        # Amazon phishing template
        amazon_subject = "Security Alert: Sign-in attempt"
        amazon_body = f'''<html>
        <body style="font-family: Arial, sans-serif; background-color: #f0f0f0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1);">
                <div style="text-align: center; margin-bottom: 20px;">
                    <img src="https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg" alt="Amazon" style="height: 60px; width: auto;">
                </div>
                
                <h2 style="color: #d32f2f; text-align: center; font-size: 22px;">Security Alert</h2>
                
                <p style="font-size: 16px; margin-bottom: 15px;"><strong>Someone who knows your password is attempting to sign-in to your account.</strong></p>
                
                <p style="margin-bottom: 5px;"><strong>When:</strong> Jan 10, 2026 02:38 PM Greenwich Mean Time</p>
                <p style="margin-bottom: 5px;"><strong>Device:</strong> Firefox Windows (Desktop)</p>
                <p style="margin-bottom: 20px;"><strong>Near:</strong> Scotland, UK</p>
                
                <p style="font-weight: bold; color: #d32f2f;">If this was you, your verification code is:</p>
                <div style="background-color: #f5f5f5; border: 2px solid #ff9900; padding: 20px; margin: 15px 0; border-radius: 4px; text-align: center;">
                    <p style="font-size: 32px; font-weight: bold; color: #000; margin: 0;">{verification_code}</p>
                </div>
                
                <p style="margin-bottom: 20px;"><strong>If you didn't request it:</strong> <a href="https://www.amazon.com/account-activity/deny" style="color: #0066cc; text-decoration: underline;">click here to deny</a></p>
                
                <p style="font-size: 11px; color: #666; border-top: 1px solid #ddd; padding-top: 15px; margin-top: 20px;">
                    <strong>Amazon.ie</strong> is a trading name for Amazon EU Sarl, for Amazon Media EU and for Amazon Services Europe Sarl, all of which have their registered office at 38 avenue John F. Kennedy, L-1855 Luxembourg.
                </p>
                
                <p style="font-size: 11px; color: #666; margin-bottom: 15px;">
                    ©2026 <strong>Amazon.com</strong>, Inc. or its affiliates. Amazon and all related marks are trademarks of Amazon.com, Inc. or its affiliates.
                </p>
                
                <p style="font-size: 11px; color: #999;">
                    <strong>Is it safe to follow this link?</strong><br>
                    The link provided in this email starts with "https://www.amazon.ie". If you prefer, copy the following link and paste it into a browser to view.<br><br>
                    <a href="https://www.amazon.ie/a/c/r/Cgy6Zek8OpqoqrW9A1rnvDHjP" style="color: #0066cc;">https://www.amazon.ie/a/c/r/Cgy6Zek8OpqoqrW9A1rnvDHjP</a>
                </p>
            </div>
        </body>
        </html>'''
        
        # Insert the template
        try:
            cur.execute("INSERT INTO Email_Templates (name, subject, body) VALUES (?, ?, ?)", 
                       ("Amazon Account Verification", amazon_subject, amazon_body))
            con.commit()
        except:
            pass
    
    con.close()

demo_templates()

# Flask app setup
app = fk.Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = 'test_key' # this is for seshion mang

# Database Functions
def create_user(username, password):#make user function
    try:
        con = sql.connect('Phishing_Simu.db')
        cur = con.cursor()
        # Create user into database sql
        cur.execute("INSERT INTO Users (username, password) VALUES (?, ?)", (username, password))
        con.commit()
        con.close()
        return True, None
    except Exception as e:
        # Return the error so the caller can show a message
        return False, str(e)
    
def get_user(username):#find user function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Find user by username sql
    cur.execute("SELECT * FROM Users WHERE username = ?", (username,))
    user = cur.fetchone()
    con.close()
    return user

def create_campaign(name, owner_id):# create a phishing campaign function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Insert campaign into database sql
    cur.execute("INSERT INTO Campaigns (name, owner_id) VALUES (?, ?)", (name, owner_id))
    campaign_id = cur.lastrowid # gets campaign id for use in tables
    con.commit()
    con.close()
    return campaign_id

def get_user_campaigns(owner_id): # find all campaigns a user is in function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get all campaigns for this user sql
    cur.execute("SELECT * FROM Campaigns WHERE owner_id = ?", (owner_id,))
    campaigns = cur.fetchall()
    con.close()
    return campaigns

def get_campaign(campaign_id): # find a campaign by id function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get a campaign by id sql
    cur.execute("SELECT * FROM Campaigns WHERE id = ?", (campaign_id,))
    campaign = cur.fetchone()
    con.close()
    return campaign

def delete_campaign(campaign_id):# delete a campaign function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Delete campaign from database sql
    cur.execute("DELETE FROM Campaigns WHERE id = ?", (campaign_id,))
    con.commit()
    con.close()

# Audit logging helper function
def log_audit_action(user_id, action, campaign_id=None, description=''):# log user actions for security audit
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert audit log entry
        cur.execute("INSERT INTO Audit_Log (user_id, action, campaign_id, description) VALUES (?, ?, ?, ?)", 
                   (user_id, action, campaign_id, description))
        con.commit()
        print(f'[AUDIT] User {user_id}: {action} - {description}')
    except Exception as e:
        print(f'[AUDIT ERROR] Failed to log action: {e}')
    finally:
        con.close()

def get_audit_logs(limit=100):# get all audit logs for admin view
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get latest audit logs with username
    cur.execute("""
        SELECT al.id, u.username, al.action, al.campaign_id, al.description, al.timestamp 
        FROM Audit_Log al 
        JOIN Users u ON al.user_id = u.id 
        ORDER BY al.timestamp DESC 
        LIMIT ?
    """, (limit,))
    logs = cur.fetchall()
    con.close()
    return logs

# Input validation helper function (Step 12 security - prevent XSS/injection)
def validate_input(text, max_length=500, allow_html=False):# prevent SQL injection and XSS via input validation
    if not text or not isinstance(text, str):
        return False
    if len(text) > max_length:
        return False
    if not allow_html:
        # Simple XSS prevention - reject if contains script tags
        dangerous = ['<script', 'javascript:', 'onerror=', 'onload=']
        if any(x in text.lower() for x in dangerous):
            return False
    return True

# Excel export helper functions
def export_campaign_to_excel(campaign_id):# export campaign analytics to excel with multiple sheets
    wb = Workbook()
    wb.remove(wb.active)  # remove default empty sheet
    
    campaign = get_campaign(campaign_id)
    campaign_name = campaign[1] if campaign else 'Campaign'
    
    # Sheet 1: Summary stats
    summary_sheet = wb.create_sheet('Summary')
    campaign_stats = get_campaign_stats(campaign_id)
    summary_sheet['A1'] = 'Campaign Name'
    summary_sheet['B1'] = campaign_name
    summary_sheet['A2'] = 'Total Targets'
    summary_sheet['B2'] = campaign_stats['targets']
    summary_sheet['A3'] = 'Total Opens'
    summary_sheet['B3'] = campaign_stats['opens']
    summary_sheet['A4'] = 'Total Clicks'
    summary_sheet['B4'] = campaign_stats['clicks']
    summary_sheet['A5'] = 'Open Rate (%)'
    summary_sheet['B5'] = campaign_stats.get('open_percentage', 0)
    summary_sheet['A6'] = 'Click Rate (%)'
    summary_sheet['B6'] = campaign_stats.get('click_percentage', 0)
    
    # Sheet 2: Email Opens
    opens = get_campaign_opens(campaign_id)
    opens_sheet = wb.create_sheet('Email Opens')
    opens_sheet['A1'] = 'Email Address'
    opens_sheet['B1'] = 'Timestamp'
    for idx, open_record in enumerate(opens, start=2):
        opens_sheet[f'A{idx}'] = open_record[0]
        opens_sheet[f'B{idx}'] = open_record[1]
    
    # Sheet 3: Link Clicks
    clicks = get_campaign_clicks(campaign_id)
    clicks_sheet = wb.create_sheet('Link Clicks')
    clicks_sheet['A1'] = 'Email Address'
    clicks_sheet['B1'] = 'Link URL'
    clicks_sheet['C1'] = 'Timestamp'
    for idx, click_record in enumerate(clicks, start=2):
        clicks_sheet[f'A{idx}'] = click_record[0]
        clicks_sheet[f'B{idx}'] = click_record[1]
        clicks_sheet[f'C{idx}'] = click_record[2]
    
    # Sheet 4: Geolocation
    geos = get_campaign_geolocations(campaign_id)
    geo_sheet = wb.create_sheet('Geolocation')
    geo_sheet['A1'] = 'IP Address'
    geo_sheet['B1'] = 'Country'
    geo_sheet['C1'] = 'Region'
    geo_sheet['D1'] = 'City'
    for idx, geo_record in enumerate(geos, start=2):
        geo_sheet[f'A{idx}'] = geo_record[0]
        geo_sheet[f'B{idx}'] = geo_record[1]
        geo_sheet[f'C{idx}'] = geo_record[2]
        geo_sheet[f'D{idx}'] = geo_record[3]
    
    # Sheet 5: Device Info
    devices = get_campaign_devices(campaign_id)
    device_sheet = wb.create_sheet('Device Info')
    device_sheet['A1'] = 'Device Type'
    device_sheet['B1'] = 'Operating System'
    device_sheet['C1'] = 'Browser'
    for idx, device_record in enumerate(devices, start=2):
        device_sheet[f'A{idx}'] = device_record[0]
        device_sheet[f'B{idx}'] = device_record[1]
        device_sheet[f'C{idx}'] = device_record[2]
    
    # Return excel file as bytes
    excel_file = BytesIO()
    wb.save(excel_file)
    excel_file.seek(0)
    return excel_file

def export_table_to_excel(table_name):# export any database table to excel (admin only)
    wb = Workbook()
    sheet = wb.active
    sheet.title = table_name[:31]  # sheet names max 31 chars
    
    try:
        con = sql.connect('Phishing_Simu.db')
        cur = con.cursor()
        # Get column names
        cur.execute(f'PRAGMA table_info({table_name})')
        columns = [col[1] for col in cur.fetchall()]
        
        # Write headers
        for col_idx, col_name in enumerate(columns, start=1):
            sheet.cell(row=1, column=col_idx, value=col_name)
        
        # Get all data
        cur.execute(f'SELECT * FROM {table_name}')
        rows = cur.fetchall()
        
        # Write data
        for row_idx, row in enumerate(rows, start=2):
            for col_idx, value in enumerate(row, start=1):
                sheet.cell(row=row_idx, column=col_idx, value=value)
        
        con.close()
        
        # Return excel file as bytes
        excel_file = BytesIO()
        wb.save(excel_file)
        excel_file.seek(0)
        return excel_file
    except Exception as e:
        print(f'[EXPORT ERROR] Failed to export table {table_name}: {e}')
        return None

# Email helper functions
def send_email(to_email, subject, body, provider='gmail'):
    print(f"[SEND_EMAIL] Starting to send email to {to_email}")
    try:
        # Determine which email provider to use
        if provider == 'gmail':# use gmail smtp server
            smtp_server = 'smtp.gmail.com'
            smtp_port = 587
            sender_email = GMAIL_USER
            sender_password = GMAIL_PASSWORD
        elif provider == 'outlook':# use outlook smtp server
            smtp_server = 'smtp-mail.outlook.com'
            smtp_port = 587
            sender_email = OUTLOOK_USER
            sender_password = OUTLOOK_PASSWORD
        else:# default to gmail if provider not recognized
            smtp_server = 'smtp.gmail.com'
            smtp_port = 587
            sender_email = GMAIL_USER
            sender_password = GMAIL_PASSWORD
        
        # Connect to SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        
        # Create message with explicit HTML content type
        msg = MIMEMultipart('alternative')
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Attach HTML content
        html_part = MIMEText(body, 'html')
        msg.attach(html_part)
        
        print(f"[SEND_EMAIL] Message created for {to_email}, body length: {len(body)}")
        if '<img' in body:
            print(f"[SEND_EMAIL] ✓ HTML contains <img> tag")
        else:
            print(f"[SEND_EMAIL] ✗ WARNING: HTML does NOT contain <img> tag!")
        
        # Send email
        server.send_message(msg)
        server.quit()
        print(f"[SEND_EMAIL] ✓ Email successfully sent to {to_email}")
        return True
    except Exception as e:
        print(f'[SEND_EMAIL] Email error: {e}')
        return False
    
def add_target(campaign_id, email):
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Add target to campaign sql
    cur.execute("INSERT INTO Campaign_Targets (campaign_id, email_address) VALUES (?, ?)", (campaign_id, email))
    con.commit()
    con.close()

def get_campaign_targets(campaign_id):
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get targets for a campaign sql
    cur.execute("SELECT * FROM Campaign_Targets WHERE campaign_id = ?", (campaign_id,))
    targets = cur.fetchall()
    con.close()
    return targets

def delete_target(target_id):
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Delete a target from campaign sql
    cur.execute("DELETE FROM Campaign_Targets WHERE id = ?", (target_id,))
    con.commit()
    con.close()

def create_email_template(name, subject, body):# create template function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert template into database sql
        cur.execute("INSERT INTO Email_Templates (name, subject, body) VALUES (?, ?, ?)", (name, subject, body))
        con.commit()
        con.close()
        return True, None
    except Exception as e:
        # Return error if template name already exists
        con.close()
        return False, str(e)

def get_email_templates():# get all templates function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get all templates from database sql
    cur.execute("SELECT id, name, subject, body FROM Email_Templates")
    templates = cur.fetchall()
    con.close()
    return templates

def get_email_template(template_id):# get single template function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get template by id sql
    cur.execute("SELECT id, name, subject, body FROM Email_Templates WHERE id = ?", (template_id,))
    template = cur.fetchone()
    con.close()
    return template

def delete_email_template(template_id):# delete template function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Delete template from database sql
    cur.execute("DELETE FROM Email_Templates WHERE id = ?", (template_id,))
    con.commit()
    con.close()

def get_campaign_opens(campaign_id):# get all email opens for campaign function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get all opens for this campaign sql
    cur.execute("SELECT email_address, timestamp FROM Email_interactions WHERE campaign_id = ? AND interaction_type = 'open' ORDER BY timestamp DESC", (campaign_id,))
    opens = cur.fetchall()
    con.close()
    return opens

def get_campaign_clicks(campaign_id):# get all link clicks for campaign function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Get all clicks for this campaign sql
    cur.execute("SELECT email_address, link_url, timestamp FROM Link_interactions WHERE campaign_id = ? AND interaction_type = 'click' ORDER BY timestamp DESC", (campaign_id,))
    clicks = cur.fetchall()
    con.close()
    return clicks

def get_campaign_stats(campaign_id):# get stats for campaign function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    # Count unique opens (not duplicate opens) - one open per email address
    cur.execute("SELECT COUNT(DISTINCT email_address) FROM Email_interactions WHERE campaign_id = ? AND interaction_type = 'open'", (campaign_id,))
    total_opens = cur.fetchone()[0]
    
    # Count total clicks (allow 100%+ if same email clicks multiple times)
    cur.execute("SELECT COUNT(*) FROM Link_interactions WHERE campaign_id = ? AND interaction_type = 'click'", (campaign_id,))
    total_clicks = cur.fetchone()[0]
    
    # Get total targets sql
    cur.execute("SELECT COUNT(*) FROM Campaign_Targets WHERE campaign_id = ?", (campaign_id,))
    total_targets = cur.fetchone()[0]
    
    con.close()
    return {'opens': total_opens, 'clicks': total_clicks, 'targets': total_targets}

def log_if_opened(campaign_id, email_address):# log email opened function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert interaction into Email_interactions table sql
        cur.execute("INSERT INTO Email_interactions (campaign_id, email_address, interaction_type) VALUES (?, ?, ?)", (campaign_id, email_address, 'open'))
        con.commit()
        print(f'[TRACKING] Email open logged: campaign_id={campaign_id}, email={email_address}')
    except Exception as e:
        print(f'[TRACKING ERROR] Failed to log open: {e}')
    finally:
        con.close()

def log_link_clicked(campaign_id, email_address, link_url):# log link click function
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert link click into Link_interactions table sql
        cur.execute("INSERT INTO Link_interactions (campaign_id, email_address, link_url, interaction_type) VALUES (?, ?, ?, ?)", (campaign_id, email_address, link_url, 'click'))
        con.commit()
        print(f'[TRACKING] Link click logged: campaign_id={campaign_id}, email={email_address}, url={link_url}')
    except Exception as e:
        print(f'[TRACKING ERROR] Failed to log click: {e}')
    finally:
        con.close()

def send_campaign_emails(campaign_id, subject, body, provider='gmail'):# send campaign emails with tracking function
    targets = get_campaign_targets(campaign_id)
    print(f"[DEBUG] Original body length: {len(body)}")
    print(f"[DEBUG] Has </body>: {'</body>' in body}")
    print(f"[DEBUG] First 200 chars: {body[:200]}")
    print(f"[DEBUG] Last 200 chars: {body[-200:]}")
    
    for target in targets:
        email = target[2] # email_address is the 3rd column
        
        # Add tracking pixel inside body before closing body tag
        encoded_email = quote(email, safe='')
        tracking_pixel = f'<img src="{BASE_URL}/track/open/{campaign_id}/{encoded_email}" width="1" height="1" style="display:none;" />'
        print(f"[DEBUG] BASE_URL value: {BASE_URL}")
        print(f"[DEBUG] Encoded email: {encoded_email}")
        print(f"[DEBUG] Tracking pixel HTML: {tracking_pixel}")
        
        # Check if body contains </body> tag
        has_body_tag = '</body>' in body
        print(f"[DEBUG] Body contains </body> tag: {has_body_tag}")
        
        # Insert pixel before </body> tag
        if has_body_tag:
            body_with_tracking = body.replace('</body>', tracking_pixel + '</body>')
            print(f"[DEBUG] Pixel inserted before </body> tag")
        else:
            body_with_tracking = body + tracking_pixel
            print(f"[DEBUG] Pixel appended to end of body (no </body> found)")
        
        # Verify pixel is actually in the body
        if tracking_pixel in body_with_tracking:
            print(f"[DEBUG] ✓ CONFIRMED: Tracking pixel is in the email body")
        else:
            print(f"[DEBUG] ✗ ERROR: Tracking pixel NOT found in body after insertion")
        
        # Replace all href links with tracking URLs (logs clicks)
        def replace_link(match):
            original_url = match.group(1)
            encoded_url = quote(original_url, safe=':/?#[]@!$&\'()*+,;=')
            tracking_url = f'{BASE_URL}/track/click/{campaign_id}/{encoded_email}?url={encoded_url}'
            return f'<a href="{tracking_url}"'
        
        body_with_tracking = re.sub(r'<a href="([^"]+)"', replace_link, body_with_tracking)
        
        print(f"[DEBUG] Sending email to {email}")
        print(f"[DEBUG] Original body length: {len(body)}")
        print(f"[DEBUG] Body with tracking length: {len(body_with_tracking)}")
        print(f"[DEBUG] Difference (pixel size): {len(body_with_tracking) - len(body)} bytes")
        
        # Send email with tracking pixel and tracked links
        result = send_email(email, subject, body_with_tracking, provider)
        print(f"[DEBUG] Email send result: {result}")

def get_geoloc(ip_address):# get geolocation data for ip function
    try:
        #call ip-api.com to get geolocation data for the given IP address
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=5)
        data = response.json()

        # check if the API returned an error
        if data.get('status') == 'fail':
            return {'country': f'Unknown ({ip_address})', 'region': data.get('message', 'Unknown'), 'city': 'Unknown'}

        #extract location from response
        return {
            'country': data.get('country', 'Unknown'),
            'region': data.get('regionName', 'Unknown'),
            'city': data.get('city', 'Unknown')
        }
    except Exception as e:
        print(f'[GEOLOC ERROR] Failed to get geolocation for IP {ip_address}: {e}')
        return {'country': f'Error ({ip_address})', 'region': 'See logs', 'city': 'API Issue'}
    
def log_geoloc(campaign_id, email_address, ip_address, country, region, city):# log geo data to database
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert geolocation data into table
        cur.execute("INSERT INTO GeoLoc (campaign_id, ip_address, country, region, city) VALUES (?, ?, ?, ?, ?)",
                    (campaign_id, ip_address, country, region, city))
        con.commit()
        print(f'[GEOLOC] Geolocation logged: campaign_id={campaign_id}, email={email_address}, ip={ip_address}, country={country}, region={region}, city={city}')
    except Exception as e:
        print(f'[GEOLOC ERROR] Failed to log geolocation: {e}')
    finally:
        con.close()

def parse_user_agent(user_agent):# break down user-agent string into device/os/browser info
    # set defaults in case we can't figure it out
    device_type = 'Unknown'
    os = 'Unknown'
    browser = 'Unknown'
    
    # check what device type it is
    if 'Mobile' in user_agent or 'Android' in user_agent or 'iPhone' in user_agent:
        device_type = 'Mobile'
    elif 'Tablet' in user_agent or 'iPad' in user_agent:
        device_type = 'Tablet'
    else:
        device_type = 'Desktop'
    
    # check what OS it is
    if 'Windows' in user_agent:
        os = 'Windows'
    elif 'Mac' in user_agent:
        os = 'macOS'
    elif 'Linux' in user_agent:
        os = 'Linux'
    elif 'Android' in user_agent:
        os = 'Android'
    elif 'iPhone' in user_agent or 'iPad' in user_agent:
        os = 'iOS'
    
    # check what browser it is
    if 'Chrome' in user_agent:
        browser = 'Chrome'
    elif 'Safari' in user_agent:
        browser = 'Safari'
    elif 'Firefox' in user_agent:
        browser = 'Firefox'
    elif 'Edge' in user_agent:
        browser = 'Edge'
    elif 'Opera' in user_agent:
        browser = 'Opera'
    
    return {'device_type': device_type, 'os': os, 'browser': browser}

def log_device_info(campaign_id, email_address, device_type, os, browser):# log device and browser info to database
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    try:
        # Insert device info into table
        cur.execute("INSERT INTO Device_info (campaign_id, device_type, os, browser) VALUES (?, ?, ?, ?)",
                    (campaign_id, device_type, os, browser))
        con.commit()
        print(f'[DEVICE] Device logged: campaign_id={campaign_id}, email={email_address}, device={device_type}, os={os}, browser={browser}')
    except Exception as e:
        print(f'[DEVICE ERROR] Failed to log device info: {e}')
    finally:
        con.close()

def get_campaign_geolocations(campaign_id):# get all geolocation data for campaign
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    cur.execute("SELECT ip_address, country, region, city FROM GeoLoc WHERE campaign_id = ? ORDER BY timestamp DESC", (campaign_id,))
    geos = cur.fetchall()
    con.close()
    return geos

def get_campaign_devices(campaign_id):# get all device info for campaign
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    cur.execute("SELECT device_type, os, browser FROM Device_info WHERE campaign_id = ? ORDER BY timestamp DESC", (campaign_id,))
    devices = cur.fetchall()
    con.close()
    return devices
        
# Flask Routes
@app.route('/register', methods=['GET', 'POST'])#reg start
def register():#register page
    if fk.request.method == 'GET': #show registration form
        return fk.render_template('register.html')
    
    if fk.request.method == 'POST':#Form submission
        username = fk.request.form['username']
        password = fk.request.form['password']
        
        # Create user
        success, err = create_user(username, password)
        if success:
            return fk.redirect('/login')
        else:
            # Show the DB error (unique constraint, etc.) to aid debugging
            error_msg = err or 'Username taken'
            return fk.render_template('register.html', error=error_msg)

@app.route('/login', methods=['GET', 'POST'])#login start
def login():
    if fk.request.method == 'GET':
        # Show login form
        return fk.render_template('login.html')
    
    if fk.request.method == 'POST':#Form submission
        username = fk.request.form['username']
        password = fk.request.form['password']
        
        # Check if user exists
        user = get_user(username)
        
        if user and user[2] == password:# If password match store in session
            fk.session['user_id'] = user[0]
            fk.session['username'] = user[1]
            # Check if user has seen warning (has_seen_warning column is at index 4)
            has_seen_warning = user[4] if len(user) > 4 else 0
            if not has_seen_warning:
                # First time login - show warning page
                return fk.redirect('/warning')
            else:
                # Already seen warning - go to dashboard
                return fk.redirect('/dashboard')
        else:# Wrong username or password
            return fk.render_template('login.html', error='Invalid credentials')

@app.route('/warning')# warning page for first login
def show_warning():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    # Show warning page
    return fk.render_template('warning.html')

@app.route('/acknowledge-warning', methods=['POST'])# mark warning as seen
def acknowledge_warning():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    user_id = fk.session['user_id']
    # Update user's has_seen_warning flag to 1
    con = sql.connect('Phishing_Simu.db')
    cur = con.cursor()
    cur.execute("UPDATE Users SET has_seen_warning = 1 WHERE id = ?", (user_id,))
    con.commit()
    con.close()
    print(f'[SECURITY] User {user_id} acknowledged warning at login')
    
    # Redirect to dashboard
    return fk.redirect('/dashboard')

@app.route('/logout')#logout start
def logout():# Clear session
    fk.session.clear()
    return fk.redirect('/login')

@app.route('/dashboard')
def dashboard():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get user's campaigns
    user_id = fk.session['user_id']
    campaigns = get_user_campaigns(user_id)
    
    # Get current selected email provider from session (default to gmail)
    selected_provider = fk.session.get('email_provider', 'gmail')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    is_admin = user[3] if user else False  # user[3] is is_admin column
    
    # Show dashboard with campaigns
    return fk.render_template('dashboard.html', campaigns=campaigns, username=fk.session['username'], selected_provider=selected_provider, is_admin=is_admin)

@app.route('/set-email-provider', methods=['POST'])
def set_email_provider():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get selected provider from form
    provider = fk.request.form.get('provider', 'gmail')
    
    # Validate provider
    if provider not in ['gmail', 'outlook']:
        provider = 'gmail'
    
    # Store in session
    fk.session['email_provider'] = provider
    fk.session.modified = True
    
    return fk.redirect('/dashboard')

@app.route('/create-campaign', methods=['GET', 'POST'])
def create_campaign_route():
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    if fk.request.method == 'GET':
        # Show create campaign form
        return fk.render_template('create-campaign.html')
    
    if fk.request.method == 'POST':
        name = fk.request.form.get('name', '')
        user_id = fk.session['user_id']
        
        # Validate input to prevent XSS/injection (Step 12 security)
        if not validate_input(name, max_length=100, allow_html=False):
            return fk.render_template('create-campaign.html', error='Invalid campaign name (max 100 chars, no scripts)')
        
        # Create campaign
        campaign_id = create_campaign(name, user_id)
        # Log audit action
        log_audit_action(user_id, 'CREATE_CAMPAIGN', campaign_id, f'Created campaign: {name}')
        return fk.redirect(f'/campaign/{campaign_id}')


def load_email_template():
    """Return an empty string so the user types the message manually.

    This function is called by `campaign_detail` to prefill the email textarea.
    It deliberately does *not* register a route; the stray decorator above it
    was removed earlier.
    """
    return ""

@app.route('/admin', methods=['GET'])# admin navigation panel route
def admin():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is is_admin column
        return 'Access Denied: Admin privileges required', 403
    
    # Show admin navigation panel
    return fk.render_template('admin.html')

@app.route('/admin/templates', methods=['GET', 'POST'])# admin templates management route
def admin_templates():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is is_admin column
        return 'Access Denied: Admin privileges required', 403
    
    if fk.request.method == 'GET':# show templates page
        templates = get_email_templates()
        return fk.render_template('admin_templates.html', templates=templates)
    
    if fk.request.method == 'POST':# Form submission for new template
        name = fk.request.form.get('name')
        subject = fk.request.form.get('subject')
        body = fk.request.form.get('body')
        
        if name and subject and body:# Check all fields filled
            success, err = create_email_template(name, subject, body)
            if success:# Template created go back to templates page
                return fk.redirect('/admin/templates')
            else:# If name taken show error
                templates = get_email_templates()
                return fk.render_template('admin_templates.html', templates=templates, error=err)
        else:# Missing fields error
            templates = get_email_templates()
            return fk.render_template('admin_templates.html', templates=templates, error='All fields required')

@app.route('/admin/templates/<int:template_id>/delete', methods=['POST'])# delete template route
def delete_template_route(template_id):
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is is_admin column
        return 'Access Denied: Admin privileges required', 403
    
    delete_email_template(template_id)# Delete template from database
    # Log audit action
    log_audit_action(fk.session['user_id'], 'DELETE_TEMPLATE', None, f'Deleted template ID: {template_id}')
    return fk.redirect('/admin/templates')# Go back to templates page

@app.route('/admin/audit-logs', methods=['GET'])# view audit logs route for admin
def view_audit_logs():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is is_admin column
        return 'Access Denied: Admin privileges required', 403
    
    # Get all audit logs
    logs = get_audit_logs(limit=500)
    return fk.render_template('admin_audit_logs.html', logs=logs)

@app.route('/admin/export-table', methods=['POST'])# export any database table to excel (admin)
def export_table():
    # Check if user is logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is is_admin column
        return 'Access Denied: Admin privileges required', 403
    
    # Get table name from form
    table_name = fk.request.form.get('table_name', '')
    
    # Simple validation - only allow known tables
    allowed_tables = ['Users', 'Campaigns', 'Email_interactions', 'Link_interactions', 'Device_info', 'GeoLoc', 'Campaign_Targets', 'Email_Templates', 'Audit_Log']
    if table_name not in allowed_tables:
        return 'Invalid table', 400
    
    # Export to excel
    excel_file = export_table_to_excel(table_name)
    if not excel_file:
        return 'Export failed', 500
    
    # Return excel file as download
    response = fk.make_response(excel_file.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename={table_name}.xlsx'
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    
    log_audit_action(fk.session['user_id'], 'EXPORT_TABLE', None, f'Exported table: {table_name}')
    return response

@app.route('/campaign/<int:campaign_id>')
def campaign_detail(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get campaign info
    campaign = get_campaign(campaign_id)
    
    if not campaign:
        return 'Campaign not found', 404
    
    # Check if user owns campaign
    if campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    # Load default body for email editor (from template or placeholder)
    default_body = load_email_template()

    # Load targets for display
    targets = get_campaign_targets(campaign_id)
    
    # Load available templates for selection
    templates = get_email_templates()
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    is_admin = user[3] if user else False  # user[3] is is_admin column

    # Show campaign page
    return fk.render_template('campaign.html', campaign=campaign, default_body=default_body, targets=targets, templates=templates, is_admin=is_admin)

@app.route('/')
def Home():
    return fk.redirect('/login')

@app.route('/campaign/<int:campaign_id>/add-target', methods=['POST'])
def add_target_route(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get email from form and validate (Step 12 security)
    email = fk.request.form.get('email', '').strip()
    
    # Simple email validation
    if '@' not in email or '.' not in email or len(email) > 100:
        return fk.redirect(f'/campaign/{campaign_id}?error=Invalid email')
    
    add_target(campaign_id, email)
    # Log audit action
    log_audit_action(fk.session['user_id'], 'ADD_TARGET', campaign_id, f'Added target: {email}')
    return fk.redirect(f'/campaign/{campaign_id}')

@app.route('/campaign/<int:campaign_id>/remove-target/<int:target_id>', methods=['POST'])
def remove_target_route(campaign_id, target_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user owns campaign
    campaign = get_campaign(campaign_id)
    if campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    delete_target(target_id)
    # Log audit action
    log_audit_action(fk.session['user_id'], 'REMOVE_TARGET', campaign_id, f'Removed target ID: {target_id}')
    return fk.redirect(f'/campaign/{campaign_id}')

@app.route('/campaign/<int:campaign_id>/send', methods=['POST'])
def send_campaign_route(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user owns campaign
    campaign = get_campaign(campaign_id)
    if campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    # Get subject and body from form and validate (Step 12 security)
    subject = fk.request.form.get('subject', '').strip()
    body = fk.request.form.get('body', '').strip()
    
    # Validate input to prevent XSS (Step 12 security)
    if not validate_input(subject, max_length=200, allow_html=False):
        return fk.redirect(f'/campaign/{campaign_id}?error=Invalid subject (max 200 chars)')
    
    if not validate_input(body, max_length=10000, allow_html=True):
        return fk.redirect(f'/campaign/{campaign_id}?error=Invalid body (max 10000 chars, no <script> tags)')
    
    if not subject or not body:
        return fk.redirect(f'/campaign/{campaign_id}?error=Subject and body required')
    
    # Get selected email provider from session
    provider = fk.session.get('email_provider', 'gmail')
    
    # Send campaign emails
    send_campaign_emails(campaign_id, subject, body, provider)
    
    # Log audit action - count how many targets
    targets = get_campaign_targets(campaign_id)
    target_count = len(targets)
    log_audit_action(
        fk.session['user_id'], 
        'SEND_CAMPAIGN', 
        campaign_id, 
        f'Sent campaign to {target_count} targets via {provider}'
    )
    return fk.redirect(f'/campaign/{campaign_id}')

@app.route('/track/open/<int:campaign_id>/<path:email_address>')#track if email opened route
def track_open(campaign_id, email_address):
    print(f'[TRACKING] Track open called: campaign_id={campaign_id}, email_address={email_address}')
    # Decode URL-encoded email address
    email_address = unquote(email_address)
    print(f'[TRACKING] Decoded email: {email_address}')
    
    # Log that email was opened
    log_if_opened(campaign_id, email_address)
    
    # Get IP address from request - check X-Forwarded-For first (for proxies/ngrok)
    ip_address = fk.request.headers.get('X-Forwarded-For', fk.request.remote_addr)
    if ',' in ip_address:
        ip_address = ip_address.split(',')[0].strip()  # get first IP if multiple
    print(f'[TRACKING] Client IP: {ip_address}')
    
    # Get geolocation for this IP
    geo_data = get_geoloc(ip_address)
    print(f'[TRACKING] Geo data: {geo_data}')
    
    # Log geolocation
    log_geoloc(campaign_id, email_address, ip_address, geo_data['country'], geo_data['region'], geo_data['city'])
    
    # Get user-agent string
    user_agent = fk.request.headers.get('User-Agent', 'Unknown')
    print(f'[TRACKING] User-Agent: {user_agent}')
    
    # Parse user-agent to get device info
    device_data = parse_user_agent(user_agent)
    print(f'[TRACKING] Device data: {device_data}')
    
    # Log device info
    log_device_info(campaign_id, email_address, device_data['device_type'], device_data['os'], device_data['browser'])
    
    # Return 1x1 transparent pixel (creates blank pixel in email)
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xFF\xFF\xFF\x21\xF9\x04\x01\x00\x00\x00\x00\x2C\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3B'
    response = fk.make_response(pixel)
    response.headers['Content-Type'] = 'image/gif'
    return response

@app.route('/track/click/<int:campaign_id>/<path:email_address>')# track link click route
def track_click(campaign_id, email_address):
    # Decode URL-encoded email address
    email_address = unquote(email_address)
    # Get the real URL from ?url= parameter and decode it
    real_url = fk.request.args.get('url')
    
    # Get IP address from request - check X-Forwarded-For first (for proxies/ngrok)
    ip_address = fk.request.headers.get('X-Forwarded-For', fk.request.remote_addr)
    if ',' in ip_address:
        ip_address = ip_address.split(',')[0].strip()  # get first IP if multiple
    print(f'[TRACKING] Click - Client IP: {ip_address}')
    
    # Get geolocation for this IP
    geo_data = get_geoloc(ip_address)
    log_geoloc(campaign_id, email_address, ip_address, geo_data['country'], geo_data['region'], geo_data['city'])
    
    # Get user-agent string
    user_agent = fk.request.headers.get('User-Agent', 'Unknown')
    
    # Parse user-agent to get device info
    device_data = parse_user_agent(user_agent)
    log_device_info(campaign_id, email_address, device_data['device_type'], device_data['os'], device_data['browser'])
    
    if real_url:
        real_url = unquote(real_url)
        # Log that link was clicked
        log_link_clicked(campaign_id, email_address, real_url)
        # Redirect to the real URL
        return fk.redirect(real_url)
    else:
        # No URL provided, return error
        return 'Invalid tracking link', 400

@app.route('/campaign/<int:campaign_id>/analytics')# view campaign analytics route
def campaign_analytics(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get campaign info
    campaign = get_campaign(campaign_id)
    
    if not campaign:
        return 'Campaign not found', 404
    
    # Check if user owns campaign
    if campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    # Get analytics data
    opens = get_campaign_opens(campaign_id)
    clicks = get_campaign_clicks(campaign_id)
    stats = get_campaign_stats(campaign_id)
    geolocations = get_campaign_geolocations(campaign_id)
    devices = get_campaign_devices(campaign_id)
    
    # Show analytics page
    return fk.render_template('analytics.html', campaign=campaign, opens=opens, clicks=clicks, stats=stats, geolocations=geolocations, devices=devices)

@app.route('/campaign/<int:campaign_id>/export', methods=['GET'])# export campaign analytics to excel
def export_campaign_analytics(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Get campaign info and verify ownership
    campaign = get_campaign(campaign_id)
    if not campaign or campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    # Export to excel
    excel_file = export_campaign_to_excel(campaign_id)
    
    # Return excel file as download
    response = fk.make_response(excel_file.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=campaign_{campaign_id}_{campaign[1].replace(" ", "_")}.xlsx'
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    
    log_audit_action(fk.session['user_id'], 'EXPORT_CAMPAIGN', campaign_id, f'Exported campaign analytics to Excel')
    return response

@app.route('/campaign/<int:campaign_id>/delete', methods=['POST'])# delete campaign route
def delete_campaign_route(campaign_id):
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user owns campaign
    campaign = get_campaign(campaign_id)
    if campaign[2] != fk.session['user_id']:
        return 'Not authorized', 403
    
    delete_campaign(campaign_id)
    return fk.redirect('/dashboard')

@app.route('/admin/database', methods=['GET','POST'])# database management route for admin
def manage_database():
    # Check if user logged in
    if 'user_id' not in fk.session:
        return fk.redirect('/login')
    
    # Check if user is admin
    user = get_user(fk.session['username'])
    if not user or not user[3]:  # user[3] is the admin column
        return 'Access Denied: Admin privileges required', 403
    
    # Get list of tables in database
    tables = []
    try:
        com = sql.connect('Phishing_Simu.db')
        cur = com.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cur.fetchall()]
        com.close()
    except Exception as e:
        print(f"[ERROR] Could not fetch tables: {e}")
    
    if fk.request.method == 'GET':
        return fk.render_template('admin_database.html', tables=tables)
    
    results = None
    query = None
    error = None
    columns = []

    if fk.request.method == 'POST':
        query = fk.request.form.get ('query','').strip()
        print(f"[DEBUG] Query received: {query}")

        if query:
            try:
                com = sql.connect('Phishing_Simu.db')
                cur = com.cursor()

                #Execute the query
                cur.execute(query)
                print(f"[DEBUG] Query starts with SELECT: {query.lower().startswith('select')}")

                # If SLECT, get results
                if query.lower().startswith('select'):
                    results = cur.fetchall()
                    # Get column names from cursor description
                    columns = [description[0] for description in cur.description]
                    print(f"[DEBUG] Got {len(results)} rows, {len(columns)} columns")
                else:
                    com.commit() # For other queries, commit changes and show confirmation msg
                    results = "Query executed successfully"

                com.close() 
            except Exception as e:
                error = str(e)
                print(f"[ERROR] Query execution failed: {e}")
    return fk.render_template('admin_database.html', results=results, query=query, error=error, tables=tables, columns=columns) 
 
if __name__ == '__main__':
    app.run(debug=True)
