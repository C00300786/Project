# STEP 2: Database Functions

## Why This Step Is Important

Data needs to persist. Without a database, everything disappears when you close the app.

### **The Problem It Solves**
You need to store:
- User accounts (username, password)
- Campaigns (campaign names, ownership)
- Targets (email addresses to send to)
- Templates (email designs)
- All tracking data (opens, clicks, geolocation)

Without a database, all this data lives only in memory and is lost on restart.

### **What Would Happen Without This**
- Create a campaign → it disappears when app restarts
- Send an email → no record of it
- User login → data lost
- Can't track anything = project is pointless

### **Real-World Impact**
When someone creates a campaign, it's stored in SQLite. When they close the app and come back tomorrow, their campaigns are still there.

**Without database:** No persistence, every session starts fresh.
**With database:** Full data continuity.

---

## **What Gets Built**

### **Database Tables**
- `Users` - stores user accounts
- `Campaigns` - stores campaign info
- `Campaign_Targets` - stores email addresses for each campaign
- `Email_Templates` - stores email designs
- `Email_interactions` - tracks opens
- `Link_interactions` - tracks clicks
- `Device_info` - tracks device/browser (Step 9)
- `GeoLoc` - tracks geolocation (Step 9)

### **Database Functions**
- `create_user()` - add new user
- `get_user()` - find user by username
- `create_campaign()` - create new campaign
- `get_campaign()` - retrieve campaign by ID
- `add_target()` - add email to campaign
- And more for templates, tracking, etc.

### **The Key Concept: CRUD Operations**
- **C**reate: Insert new records
- **R**ead: Query existing records
- **U**pdate: Modify records
- **D**elete: Remove records

---

## **Why SQLite?**

| Reason | Benefit |
|--------|---------|
| No server needed | Just a file, no setup |
| Built-in to Python | No extra install |
| Perfect for learning | Easier than MySQL/PostgreSQL |
| Sufficient for project scope | Handles millions of records fine |

---

## **Connection to Other Steps**

**Step 2 is required by:**
- Every other step (they all need data storage)
- Step 3 stores user accounts here
- Step 4-6 store campaigns and templates here
- Step 7-9 store tracking data here

**Without Step 2:** Nothing persists, project doesn't work.

---

## **Success Criteria**

Step 2 is complete when:
- ✅ Database file `Phishing_Simu.db` is created
- ✅ All tables exist with correct schemas
- ✅ Foreign key constraints work
- ✅ Can insert/read/delete data without errors
- ✅ `setup_database()` runs at startup

---

## **Key Learning Outcomes**

After Step 2, you understand:
- SQL basics (CREATE TABLE, INSERT, SELECT)
- Database schemas and relationships
- Foreign keys and data integrity
- CRUD operations in Python
- Transaction handling (commit)
