@echo off
echo Creating test executable...
copy test_simple.py test_antivirus.exe
echo Test file created.
dir test_antivirus.exe
timeout /t 5
echo Checking if file still exists...
dir test_antivirus.exe