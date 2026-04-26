# STEP 1: Flask Web Server Setup

## Why This Step Is Important

Without a web server, there is no application. Flask is the foundation that makes everything else possible.

### **The Problem It Solves**
You need a way for users to access your application through a web browser. Flask provides:
- HTTP server (listens on port 5000)
- URL routing (maps URLs to functions)
- HTML template rendering
- Request/response handling

### **What Would Happen Without This Step**
- No website to access
- No way for users to interact with the system
- Everything would just be Python scripts, not a web application
- No authentication, no campaigns, no tracking - nothing

### **Real-World Impact**
When someone goes to `http://localhost:5000`, Flask:
1. Accepts the HTTP request
2. Routes it to the correct function
3. Renders an HTML page
4. Sends it back to the browser

**Without Flask:** User gets an error, nothing works.
**With Flask:** User sees a login page.

---

## **What Gets Built**

### **The Flask Server**
```python
app = fk.Flask(__name__)  # Creates the web application
app.secret_key = 'test_key'  # Enables session management
```

### **Routes** (URL mappings)
- `/login` → shows login page
- `/register` → shows registration page
- `/dashboard` → shows user's campaigns
- `/campaign/<id>` → shows specific campaign

### **Templates** (HTML pages)
- `login.html` - Login form
- `register.html` - Registration form
- Other pages rendered from Python functions

### **Session Management**
- Keeps users logged in
- Stores user_id in session
- Protects routes (only logged-in users see dashboard)

---

## **Why Flask Specifically?**

| Feature | Why It Matters |
|---------|---|
| Lightweight | Don't need heavy framework bloat |
| Flexible routing | Easy to add new pages/features |
| Jinja2 templates | Render dynamic HTML with Python |
| Session support | Keep users logged in |
| Built for learning | Perfect for understanding web fundamentals |

---

## **Connection to Other Steps**

**Step 1 enables:**
- Step 2: Database needs a web server to serve data
- Step 3: Authentication needs Flask sessions
- Step 4+: All features require Flask routes

**Without Step 1:** Steps 2-14 have nowhere to run.

---

## **Success Criteria**

Step 1 is complete when:
- ✅ Flask server starts without errors (`python src/app.py`)
- ✅ Can access `http://localhost:5000`
- ✅ Pages load (even if they error out due to missing database)
- ✅ Basic routing works

---

## **Key Learning Outcomes**

After completing Step 1, you understand:
- How web servers work
- URL routing and request handling
- Flask's request/response cycle
- Template rendering basics
- How sessions persist user state
