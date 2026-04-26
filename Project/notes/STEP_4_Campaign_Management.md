# STEP 4: Campaign Management

## Why This Step Is Important

You need a way to organize phishing campaigns. Without campaign management, you're just sending random emails.

### **The Problem It Solves**
Phishing simulations need structure:
- Create separate campaigns for different groups
- Give each campaign a unique name
- Track which campaign had what results
- Delete old campaigns

Without campaign management, everything is mixed together.

### **What Would Happen Without This**
- All emails get grouped into one campaign
- Can't compare "Q1 vs Q2 training campaigns"
- Can't target different departments separately
- Results are meaningless (can't isolate what worked)

### **Real-World Impact**
A company runs 3 phishing awareness campaigns:
- January: Target new employees
- February: Target finance dept
- March: Target IT dept

Each campaign needs separate tracking. Step 4 makes this possible.

---

## **What Gets Built**

### **Campaign Functions**
- `create_campaign()` - Create new campaign
- `get_campaign()` - Retrieve by ID
- `get_user_campaigns()` - Get all campaigns for a user
- `delete_campaign()` - Delete old campaign

### **Campaign Properties**
- Name (user-defined)
- Owner (which user created it)
- Timestamp (when created)
- Foreign key to Users (ownership)

### **Campaign Dashboard**
- Shows all user's campaigns
- Can click to edit/view each campaign
- Can delete campaigns

---

## **Why Campaign Separation Matters**

| Benefit | Why It Matters |
|---------|---|
| Organizational | Different campaigns for different needs |
| Comparison | Compare Q1 vs Q2 results |
| Isolation | One campaign doesn't affect another |
| Cleanup | Delete old campaigns without affecting others |

---

## **Connection to Other Steps**

**Step 4 is required by:**
- Step 5 (campaigns send emails)
- Step 6 (add targets to campaigns)
- Step 8 (analytics for each campaign)
- All tracking (linked to campaign_id)

**Without Step 4:** No way to organize, no meaningful tracking.

---

## **Success Criteria**

Step 4 is complete when:
- ✅ User can create campaign with name
- ✅ Campaign appears in user's list
- ✅ Can view specific campaign details
- ✅ Can delete campaign
- ✅ Campaign ownership is enforced (user A can't see user B's campaigns)
- ✅ Campaign database records persist

---

## **Key Learning Outcomes**

After Step 4, you understand:
- Ownership and data separation
- Creating logical groupings in applications
- Database relationships (user → campaign)
- Basic CRUD operations for business data
