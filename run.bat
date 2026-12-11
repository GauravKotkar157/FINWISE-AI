@echo off
title FinWise AI - Personal Finance & Investment Advisor
echo =====================================================================
echo  FinWise AI - Plan * Save * Invest
echo  Personal Finance & Investment Advisor Portal
echo =====================================================================
echo.
echo Starting local web server...
echo.
start "" http://127.0.0.1:5000
python app.py
pause
