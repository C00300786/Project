# STEP 7: Email Tracking Infrastructure

## Why This Step Is Important

Without tracking, you don't know what happened. Metrics are everything in security awareness training.

### **The Problem It Solves**
You need answers to:
- WHO opened the email?
- WHO clicked which links?
- WHEN did they open/click?

Without tracking, all the emails are sent and... nothing. No data, no metrics, training effectiveness unknown.

### **What Would Happen Without This**
- Send 100 phishing emails
- Can't see who opened them
- Can't see who fell for it
- No metrics = can't measure awareness improvement
- Training outcome is unknown

### **Real-World Impact**
Company sends phishing test:
- Want to know: "50% opened? 30% clicked? Which department?"
- Without tracking: Total mystery
- With tracking: "50% opened, 30% clicked, IT dept had 80% open rate"

Metrics drive training decisions.

---

## **What Gets Built**

### **Tracking Pixel** (tracks opens)
- 1x1 GIF image inserted in email body (invisible)
- When email client loads image → server logs open
- Route: `/track/open/<campaign_id>/<email>`
- Stored in `Email_interactions` table

### **Click Tracking** (tracks link clicks)
- Rewrite all links to point to tracking URL first
- Tracking URL records click, then redirects to real URL
- Route: `/track/click/<campaign_id>/<email>?url=<real_url>`
- Stored in `Link_interactions` table

### **Tracking Data Collected**
- Which email address interacted
- What timestamp
- What interaction type (open or click)
- Which campaign

### **Database Tables**
- `Email_interactions` - stores opens
- `Link_interactions` - stores clicks

---

## **Why This Works**

| Tracking Type | How It Works | Pros | Cons |
|---|---|---|---|
| **Pixel** | Image load triggers log | Works in background | Some clients block images |
| **Links** | Click redirects through server | Very reliable | Only tracks users who click |

Both together give complete picture.

---

## **Connection to Other Steps**

**Step 7 is required by:**
- Step 8 (analytics displays this data)
- Step 9 (geolocation captured during tracking)
- Step 10 (analysis scores based on tracked effectiveness)

**Without Step 7:** No data = no metrics = project fails.

---

## **Success Criteria**

Step 7 is complete when:
- ✅ Tracking pixel loads when email opened (check Flask logs)
- ✅ Link clicks redirect to intended URL
- ✅ Open data stored in Email_interactions table
- ✅ Click data stored in Link_interactions table
- ✅ Email address and timestamp recorded
- ✅ Pixel works even if images partially blocked
- ✅ Multiple recipients tracked separately

---

## **Key Learning Outcomes**

After Step 7, you understand:
- How email tracking works (pixel + URL rewriting)
- HTTP request routing and logging
- Geolocation and device data collection
- Data persistence for analytics
