# Admin Dashboard - Quick Start Guide

## 🚀 Getting Started with Dynamic Configuration

This guide helps you configure MikroTik stations and payment methods through the admin dashboard.

## 📍 Accessing the Dashboard

1. **Navigate to**: `http://your-domain/pages/dashboard.html`
2. **Login** with your admin credentials
3. You'll see the main dashboard with statistics

## 🌐 Managing MikroTik Stations

### Why This Matters
Instead of editing configuration files or environment variables, you can now add multiple MikroTik routers through the dashboard!

### Add Your First Station

1. **Click** "🌐 MikroTik Stations" in the left sidebar
2. **Click** "+ Add Station" button
3. **Fill in the form**:
   - **Station Name**: "Main Branch" (or any name)
   - **IP Address**: The IP of your MikroTik router (e.g., 192.168.1.1)
   - **Port**: Usually 8728 (default)
   - **Username**: Your MikroTik admin username
   - **Password**: Your MikroTik admin password
   - **Profile Name**: Default is "default"
   - **Identity** (optional): Router identity name
   - **Use SSL**: Check if your MikroTik has SSL enabled

4. **Save** - The station is automatically set as default

### Edit a Station

1. Go to "🌐 MikroTik Stations"
2. Find your station and click **Edit**
3. Make changes and click **Save**
4. Click **Test Connection** to verify it works

### Test Connection

1. Go to "🌐 MikroTik Stations"
2. Click **Edit** on a station
3. Click **Test Connection** button
4. Status will show:
   - ✅ **Active** - Connection successful
   - ❌ **Failed** - Check IP, username, password

### Multiple Stations

You can add multiple MikroTik routers:
- First station is automatically **Default**
- System uses default for user creation
- Mark different stations as default as needed

### Delete a Station

1. Go to "🌐 MikroTik Stations"
2. Find your station and click **Delete**
3. ⚠️ Cannot delete the last station - must have at least one

## 📱 Managing Payment Methods

### Why This Matters
Configure where payments are received without editing code!

### Understanding Payment Types

#### Paybill
- For businesses with M-Pesa Paybill account
- Requires: Paybill Number + Account Reference
- Used for online payments via STK Push

#### Till
- For retail/small business with Till number
- Requires: Till Number only
- Alternative payment method

### Add Paybill Payment Method

1. **Click** "📱 Payment Methods" in sidebar
2. **Click** "+ Add Payment Method"
3. **Select Type**: "Paybill"
4. **Fill in**:
   - **Name**: "Main Paybill" or any name
   - **Paybill Number**: Your M-Pesa Paybill (600123, etc.)
   - **Account Reference**: WiFi service code (WifiService, etc.)
   - **Description** (optional): Notes about this method

5. **Save** - Automatically set as default

### Add Till Payment Method

1. **Click** "📱 Payment Methods"
2. **Click** "+ Add Payment Method"
3. **Select Type**: "Till"
4. **Fill in**:
   - **Name**: "Shop Till" or any name
   - **Till Number**: Your M-Pesa Till (547858, etc.)
   - **Description** (optional): Where this till is used

5. **Save**

### Edit Payment Method

1. Go to "📱 Payment Methods"
2. Find the method and click **Edit**
3. Update information
4. **Save**

### Multiple Payment Methods

You can have:
- Multiple Paybill accounts (one is default)
- Multiple Till numbers (one is default)
- Both Paybill AND Till active at same time

### Delete Payment Method

1. Go to "📱 Payment Methods"
2. Find the method and click **Delete**
3. ⚠️ Must keep at least one method per type

## ✅ Verification Checklist

After setting up, verify everything works:

- [ ] Added at least one MikroTik Station
- [ ] Station marked as Default
- [ ] Test Connection shows "Active" status
- [ ] Added at least one Payment Method
- [ ] Payment Method marked as Default
- [ ] System shows configured stations: `GET /api/admin/stations/public/default`
- [ ] System shows payment method: `GET /api/admin/payment-methods/public/default`

## 🔄 How System Uses Your Configuration

### When User Registers
1. System checks MikroTik default station
2. Creates user on that router
3. Assigns to WiFi plan

### When User Pays
1. System checks default payment method
2. Initiates M-Pesa payment
3. Receives confirmation
4. Activates user service

### No More Hardcoding!
- Before: Edit `.env` file and restart
- Now: Update dashboard and changes work immediately

## 🆘 Common Issues

### "Cannot delete the last station"
**Solution**: Add another station first, then delete old one

### "Cannot delete the last payment method"
**Solution**: Add another method of same type first

### Connection test fails with valid credentials
**Possible causes**:
- Firewall blocking port 8728 (or your custom port)
- MikroTik API service not running
- IP address incorrect
- Username/password typo

**Solution**: 
- Check firewall rules
- Verify MikroTik is accessible from server
- Test with MikroTik terminal to confirm credentials

### Payment method won't save
**Check**:
- Paybill: Number is 10 digits max, account reference provided
- Till: Number is 10 digits max
- Payment Method Name is filled in

## 📊 Dashboard Statistics

The main dashboard shows:
- **Total Users**: How many registered
- **Active Users**: Currently connected
- **WiFi Plans**: Available packages
- **Total Revenue**: Money received
- **Revenue Trend**: Chart showing income over time

## 🔐 Security Notes

✅ Only admin can access configuration
✅ Passwords are stored securely
✅ Public API endpoints don't expose passwords
✅ All changes are logged

## 📞 Quick Reference

| Feature | Location | Action |
|---------|----------|--------|
| Add Station | Sidebar → 🌐 MikroTik Stations | Click + Add Station |
| Edit Station | Station Table | Click Edit button |
| Test Connection | Station Modal | Click Test Connection |
| Delete Station | Station Table | Click Delete button |
| Add Payment | Sidebar → 📱 Payment Methods | Click + Add Method |
| Edit Payment | Payment Table | Click Edit button |
| Delete Payment | Payment Table | Click Delete button |

## 🎓 Tips & Tricks

1. **Name your stations clearly** - "Main Branch", "Backup Router", etc.
2. **Test connection regularly** - Catches issues early
3. **Document payment methods** - Add description for clarity
4. **Keep one backup station** - Ensures system keeps working
5. **Review settings monthly** - Update if credentials change

## 🚀 You're Ready!

Your WiFi system is now configured and ready for:
- ✅ User registration (creates on MikroTik)
- ✅ Payment processing (uses configured method)
- ✅ Automatic user activation
- ✅ Easy configuration management

Enjoy your dynamic configuration system! 🎉
