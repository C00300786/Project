# STEP 3: Authentication Routes

## Why This Step Is Important

You need to prevent unauthorized access. Without authentication, anyone could create malicious campaigns.

### **The Problem It Solves**
Phishing simulation is powerful and dangerous. You must:
- Verify user identity (login, register)
- Protect registered user accounts
- Keep user accounts separate (user A can't see user B's campaigns)
- Store passwords safely

Without authentication, the system is vulnerable to misuse.

### **What Would Happen Without This**
- Anyone can access the system without password
- One user can see/modify another user's campaigns
- No admin privileges (everyone has full access)
- Tool could be stolen and misused
- Violates security best practices

### **Real-World Impact**
When someone logs in with username/password:
1. System verifies credentials
2. Session created (proof of login)
3. User can access their own data
4. They can't access other users' campaigns

**Without authentication:** System is open to everyone, no separation of data.
**With authentication:** Each user has private, protected access.

---

## **What Gets Built**

### **Authentication Routes**
- `/register` - Create new account
- `/login` - Login with credentials
- `/logout` - Logout and clear session

### **Session Management**
- `fk.session` - Flask's built-in session storage
- Keeps user_id after login
- Allows checking "is user logged in?"
- Cleared on logout

### **Authorization**
- Routes check if `user_id` in session
- If not logged in → redirect to `/login`
- Protects sensitive routes (campaigns, admin)

### **Admin Role**
- `is_admin` flag in Users table
- Admin users can access `/admin` routes
- Regular users cannot

---

## **Why Session-Based Auth?**

| Feature | Why It Works |
|---------|---|
| Session storage | Remember user after login |
| Password checking | Verify credentials |
| Role system | Different access levels |
| Global protection | All protected routes use it |

---

## **Connection to Other Steps**

**Step 3 is required by:**
- Step 4 (campaigns owned by user)
- Step 10+ (admin features)
- Every protected route needs session check

**Without Step 3:** No user separation, no admin control, system is unsafe.

---

## **Success Criteria**

Step 3 is complete when:
- ✅ User can register new account
- ✅ User can login with registered credentials
- ✅ Session persists after login
- ✅ Logout clears session
- ✅ Unprotected routes accessible without login
- ✅ Protected routes redirect to login if not authenticated
- ✅ Admin routes only accessible to admin users

---

## **Key Learning Outcomes**

After Step 3, you understand:
- How web authentication works
- Session management and cookies
- Password handling (security basics)
- Authorization vs authentication
- Role-based access control
