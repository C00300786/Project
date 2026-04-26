# STEP 5: Email Sending (Gmail/Outlook SMTP)

## Why This Step Is Important

This is where the simulation actually HAPPENS. Without sending emails, the entire project is pointless.

### **The Problem It Solves**
You need to actually send emails to targets using real email providers:
- Connect to Gmail or Outlook SMTP servers
- Authenticate with credentials
- Format emails properly
- Insert tracking pixel into email body
- Rewrite links so clicks are tracked
- Handle errors gracefully

Without this step, campaigns exist but nothing gets sent.

### **What Would Happen Without This**
- Create campaign with targets → nothing happens
- Targets never receive emails
- No tracking data because no emails sent
- System is just a database, not functional

### **Real-World Impact**
When user clicks "Send Campaign":
1. Connect to Gmail/Outlook
2. For each target, modify email:
   - Insert tracking pixel before `</body>`
   - Rewrite links with tracking URL
3. Send email to target
4. Email arrives in their inbox with tracking built-in

**Without Step 5:** Campaigns created but never deployed.
**With Step 5:** Emails actually reach targets.

---

## **What Gets Built**

### **Email Sending Functions**
- `send_email()` - Connect to SMTP server, send email
- `send_campaign_emails()` - Send to all targets in campaign

### **Tracking Integration** (built into Step 5)
- Insert tracking pixel: `<img src="/track/open/..." />`
- Rewrite links: `<a href="/track/click/..." />`
- Both are invisible to email recipient

### **SMTP Configuration**
- Gmail: `smtp.gmail.com:587`
- Outlook: `smtp-mail.outlook.com:587`
- Both use TLS encryption
- Requires app password (not regular password)

### **Email Structure**
- MIME multipart message
- HTML content (not plain text)
- Proper headers (From, To, Subject)
- Character encoding

---

## **Why This Matters Technically**

| Component | Why It's Important |
|-----------|---|
| SMTP connection | Actually sends emails |
| Authentication | Proves you own the email account |
| Link rewriting | Enables click tracking |
| Pixel insertion | Enables open tracking |
| Error handling | Graceful failure if something breaks |

---

## **Connection to Other Steps**

**Step 5 is required by:**
- Step 7 (tracking only works if email is sent)
- Step 8 (analytics has no data without emails)
- Step 9 (geolocation captured when email is clicked)

**Without Step 5:** Entire project has no data to work with.

---

## **Success Criteria**

Step 5 is complete when:
- ✅ Can send email to real Gmail/Outlook account
- ✅ Email arrives in target's inbox
- ✅ Tracking pixel is in email (inspect HTML)
- ✅ Links are rewritten with tracking URLs
- ✅ No errors on sending
- ✅ Multiple targets get multiple emails
- ✅ Works with both Gmail and Outlook

---

## **Key Learning Outcomes**

After Step 5, you understand:
- SMTP protocol and email sending
- MIME message structure
- Authentication with external services
- Link manipulation and URL rewrites
- Error handling for network operations
