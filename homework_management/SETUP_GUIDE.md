# Quick Setup Guide - Multi-Teacher Management

## 📋 System Overview

This homework management system is designed to support **100+ independent teachers**, each managing their own student groups with complete data isolation.

## 🚀 Step-by-Step Setup for 50 Teachers

### **Step 1: Login as Admin**
```
URL: http://localhost:5000/login
Username: admin
Password: admin123
```

### **Step 2: Create Teacher Accounts**
1. Go to **Admin Dashboard** → **Users Management** → **Add New User**
2. Fill in details:
   - **Username**: teacher1, teacher2, etc.
   - **Email**: teacher1@school.com, teacher2@school.com, etc.
   - **Full Name**: Teacher Name
   - **Role**: Teacher
   - **Password**: Secure password (min 6 characters)
3. Repeat for all 50 teachers

### **Step 3: Create Student Accounts**
1. Go to **Add New User**
2. Fill in details:
   - **Username**: student1, student2, etc.
   - **Email**: student@school.com
   - **Full Name**: Student Name
   - **Role**: Student
   - **Password**: Secure password
3. Repeat for all students

### **Step 4: Bulk Assign Students to Teachers**
1. Go to **Admin Dashboard** → **Users Management**
2. Click **"Bulk Assign Students"** button
3. Select a teacher from dropdown
4. Hold `Ctrl` (or `Cmd` on Mac) and select multiple students
5. Click **"Assign Selected Students"**
6. Repeat for each teacher

**OR use individual assignment:**
1. In Users Management table, click **"Assign"** button next to a student
2. Select the teacher to assign
3. Click **"Assign Student"**

### **Step 5: Teachers Login and Manage Class**

**Teacher Login:**
- URL: http://localhost:5000/login
- Use teacher credentials

**Teacher Dashboard Shows:**
- ✅ List of assigned students with submission counts
- ✅ Upload homework button
- ✅ Link to "Manage My Students"

**Teacher Can:**
- Upload homework with files
- View student submissions
- Remove students from class (but cannot add - must contact admin)

### **Step 6: Students Login and View Homework**

**Student Login:**
- URL: http://localhost:5000/login
- Use student credentials

**Student Dashboard Shows:**
- ✅ Their assigned teacher's homework
- ✅ File attachments from teacher
- ✅ Submit/update homework answers

## 📊 Data Isolation Explained

### **Complete Separation Between Teachers:**

#### Teacher 1 sees:
- Only their assigned students
- Only their uploaded homework
- Only submissions from their students

#### Teacher 2 sees:
- Completely different student list
- Completely different homework assignments
- Completely different submissions

**No cross-contamination even with 100+ teachers!**

### **Student sees:**
- Only homework from their assigned teacher
- Cannot view other teachers' homework
- Cannot see other students' submissions

## 🔧 Key Features for Multi-Teacher Management

| Feature | Description |
|---------|-------------|
| **Teacher Isolation** | Each teacher's data is 100% separate from others |
| **Bulk Assignment** | Assign 10-100 students to a teacher in one operation |
| **Student Management** | Teachers can view and remove their students |
| **Admin Oversight** | Admin has full dashboard with statistics |
| **Scalable** | Works efficiently with 50, 100, or 1000 teachers |

## 📈 Recommended Setup Workflow

```
1. Admin Creates All Teachers (5 minutes)
   └─ teacher@school.com (x50)

2. Admin Creates All Students (10 minutes)
   └─ student@school.com (x500)

3. Admin Bulk Assigns Students (5 minutes per teacher)
   └─ Teacher 1: Assign 50 students
   └─ Teacher 2: Assign 50 students
   └─ ... (repeat)

4. Teachers Login and Manage (Ongoing)
   └─ Upload homework
   └─ View submissions
   └─ Manage their students
```

## 🆘 Common Scenarios

### **Scenario 1: Teacher X wants to see their students**
1. Teacher X logs in
2. Goes to **Manage My Students** button on dashboard
3. Sees complete list of their assigned students with:
   - Name and email
   - Assignment date
   - Number of submissions
   - Remove button (if needed)

### **Scenario 2: Moving a student to a different teacher**
1. Admin logs in
2. Goes to **Users Management**
3. Find the student in the list
4. Click **"Assign"** button
5. Select new teacher
6. Previous assignment is automatically removed
7. Student now sees only the new teacher's homework

### **Scenario 3: New teacher joins mid-year**
1. Admin creates new teacher account
2. Admin goes to **Bulk Assign Students**
3. Selects new teacher
4. Selects all students for that teacher
5. Done! New teacher now sees all students

## 🔐 Security Notes

- Each teacher can ONLY manage their own data
- Students cannot see other students' work
- Admin can see everything but cannot upload homework
- Passwords are securely hashed
- All assignments are logged with timestamps

## 📱 Responsive Design

The system works on:
- ✅ Desktop computers
- ✅ Tablets
- ✅ Mobile phones

Teachers can upload homework and check submissions on the go!

## 🎯 Best Practices

1. **Clear Naming Convention**: Use teacher01, teacher02, etc., for organization
2. **Email Convention**: teacher1@school.com for easy identification
3. **Regular Backups**: Back up homework.db regularly
4. **Batch Operations**: Use bulk assign for time-saving
5. **Monitor Usage**: Check admin dashboard for system health

## 📞 Support

If a teacher reports they can't see their students:
1. Check if students are assigned (Users Management)
2. Verify student login works
3. Ensure teacher account is active
4. Check database is not corrupted

---

**Ready to manage 50+ teachers? Start with Step 1!**
