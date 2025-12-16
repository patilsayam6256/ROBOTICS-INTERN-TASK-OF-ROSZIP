# Quick Start Guide

## For Impatient Users (3-Minute Setup)

### 1. Install
```bash
pip install -r requirements.txt
```

### 2. Run
```bash
python app.py
```

### 3. Open Browser
```
http://localhost:5000
```

### 4. Test Immediately
- Download test package: `test_packages/correct_pick_and_place.zip`
- Upload and click "Check Code"
- Click "Run Simulation"
- Done! ✓

---

## Video Demo Script (1-2 minutes)

**Shot 1: Opening**
- "Welcome to ROS Code Checker - the fastest way to validate your robotic arm code"
- Show web interface landing page

**Shot 2: Upload & Check**
- Drag correct_pick_and_place.zip into upload area
- Click "Check Code"
- Show passing validation report with ✓ marks

**Shot 3: Simulation**
- Click "Run Simulation"
- Show simulation executing with joint updates
- Display success status

**Shot 4: Error Detection**
- Upload faulty_pick_and_place.zip
- Click "Check Code"
- Show multiple errors highlighted in red
- "See? Errors are caught before wasting time on simulation"

**Shot 5: Closing**
- "ROS Code Checker saves time and prevents bugs"
- "Check it out at: [GitHub link]"

---

## Command Line Examples

### Quick Check
```bash
python code_checker.py test_packages/correct_pick_and_place.zip
```

### Run Simulation
```bash
python simulation_runner.py test_packages/correct_pick_and_place/
```

### Start Web Server
```bash
export FLASK_ENV=development
python app.py
```

---

## Troubleshooting Quick Fixes

**Port 5000 in use?**
```bash
python app.py --port 5001
```

**Python version issue?**
```bash
python3 app.py
```

**Module not found?**
```bash
pip install --upgrade -r requirements.txt
```

---

## File Structure at a Glance

```
Your Project
├── app.py                    ← Run this
├── code_checker.py
├── simulation_runner.py
├── templates/index.html
├── test_packages/            ← Download from here to test
├── uploads/                  ← Your uploaded files go here
└── README.md
```

---

## Next Steps

1. ✓ Run the tool
2. ✓ Test with provided packages
3. ✓ Upload your own ROS package
4. ✓ Iterate on errors
5. ✓ Deploy to production

**That's it!** 🚀
