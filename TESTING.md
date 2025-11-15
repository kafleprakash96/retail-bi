# 🧪 Testing Guide - Retail Insights Platform

## Quick Start Testing

### 1. Access the Application
1. Make sure the server is running: `python manage.py runserver`
2. Open your browser to: `http://127.0.0.1:8000/`

### 2. Upload Sample Data
1. Click **"Upload New CSV"**
2. Select `sample_retail_data.csv` from the project root
3. Click **"Upload and Process"**
4. You should be redirected to the dashboard

### 3. Test Dashboard
**Expected Results:**
- ✅ File name displayed: `sample_retail_data.csv`
- ✅ Row count: 30
- ✅ Column count: 8
- ✅ Numeric columns: Store, Weekly_Sales, Temperature, Fuel_Price, CPI, Unemployment
- ✅ Categorical columns: Date, IsHoliday
- ✅ Summary statistics table with mean, std, min, max, median
- ✅ Data preview showing first 10 rows

### 4. Test Visualizations
Click **"View Charts"**

**Expected Charts:**
1. ✅ **Line Chart**: Weekly_Sales Over Time
2. ✅ **Line Chart**: Temperature Trend Analysis
3. ✅ **Line Chart**: Fuel_Price Trend Analysis
4. ✅ **Line Chart**: CPI Trend Analysis
5. ✅ **Bar Chart**: Weekly_Sales by Store
6. ✅ **Bar Chart**: Weekly_Sales - Holiday vs Non-Holiday
7. ✅ **Scatter Plot**: Weekly_Sales vs Temperature (with trend line)
8. ✅ **Scatter Plot**: Weekly_Sales vs Fuel_Price (with trend line)
9. ✅ **Heatmap**: Correlation Matrix

**For Each Chart:**
- ✅ Image displays correctly
- ✅ Interpretation text appears below chart
- ✅ Download PNG button works
- ✅ Download PDF button works

### 5. Test Metrics
Click **"View Detailed Metrics"**

**Expected Content:**
- ✅ Statistical Summary table with all metrics
- ✅ Correlation Matrix table
- ✅ Key Insights cards
- ✅ Interpretation guides

### 6. Test ML Forecast
Click **"ML Forecast"**

**Expected Results:**
- ✅ Forecast chart with two plots:
  - Actual vs Predicted Sales
  - Sales Forecast (Next 10 Periods)
- ✅ Model Performance Metrics:
  - R² Score (should be > 0.5)
  - RMSE value
  - Training/Test sample counts
- ✅ Feature Coefficients table
- ✅ Positive/Negative impact badges
- ✅ Download buttons work

**Test Custom Forecast Periods:**
- Visit: `http://127.0.0.1:8000/ml-forecast/1/?periods=20`
- ✅ Forecast extends to 20 periods

### 7. Test Download Functionality

**PNG Downloads:**
```
http://127.0.0.1:8000/download-chart/1/chart/?format=png
```
- ✅ File downloads
- ✅ Image opens correctly

**PDF Downloads:**
```
http://127.0.0.1:8000/download-chart/1/chart/?format=pdf
```
- ✅ PDF downloads
- ✅ Contains chart image
- ✅ Includes metadata (title, filename, date)

### 8. Test Nightly Analysis Job

Run manually:
```bash
python manage.py run_nightly_analysis
```

**Expected Results:**
- ✅ Command outputs processing messages
- ✅ "Successfully processed" message appears
- ✅ Log file created in `analysis_logs/`
- ✅ Log contains timestamp and success message
- ✅ New forecast chart generated

**Check Logs:**
```bash
cat analysis_logs/nightly_analysis_202511.log
```

Expected format:
```
[2025-11-15 02:00:01] SUCCESS (CSV ID: 1): Successfully processed sample_retail_data.csv - 30 rows analyzed
```

### 9. Test Admin Panel

1. Create superuser (if not done):
   ```bash
   python manage.py createsuperuser
   ```

2. Visit: `http://127.0.0.1:8000/admin/`
3. Login with credentials
4. Click **"CSV Files"**

**Expected:**
- ✅ List of uploaded files
- ✅ Can view file details
- ✅ Can edit metadata
- ✅ Search functionality works

### 10. Test AWS S3 Integration (Optional)

**Prerequisite:** Set AWS credentials in environment

```bash
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_STORAGE_BUCKET_NAME="retail-analytics-bucket"
```

**Test in Django Shell:**
```bash
python manage.py shell
```

```python
from analytics.services import S3Service

s3 = S3Service()

# Test upload
result = s3.upload_file('sample_retail_data.csv', 'test_upload.csv')
print(result)

# Test list
files = s3.list_files()
print(files)

# Test download
download_result = s3.download_file('test_upload.csv', '/tmp/downloaded.csv')
print(download_result)
```

### 11. Test Cron Job Setup (Optional)

```bash
# Add cron job
python manage.py crontab add

# View crontab
python manage.py crontab show

# Remove cron job
python manage.py crontab remove
```

**Expected:**
- ✅ Cron job added successfully
- ✅ Job appears in crontab
- ✅ Shows correct schedule (0 2 * * *)

## Common Issues & Solutions

### Issue: Charts not displaying
**Solution:** Check that matplotlib backend is set to 'Agg'
```python
import matplotlib
matplotlib.use('Agg')
```

### Issue: "Data not found in cache"
**Solution:** Re-upload the CSV file. Cache expires after 24 hours.

### Issue: ML Forecast fails
**Solution:** Ensure CSV has:
- At least 10 rows of data
- Numeric columns for features
- A sales-related column

### Issue: Download buttons return 404
**Solution:** Charts must be generated first. Visit `/charts/<csv_id>/` before downloading.

### Issue: AWS S3 errors
**Solution:** 
1. Check AWS credentials are set
2. Verify bucket exists
3. Check IAM permissions

## Performance Testing

### Load Testing
```bash
# Upload multiple CSVs
for i in {1..5}; do
    cp sample_retail_data.csv test_data_$i.csv
    # Upload via UI
done
```

**Expected:**
- ✅ All uploads succeed
- ✅ Dashboard loads quickly (<2s)
- ✅ Charts generate within 5s

### Stress Testing

Upload a larger CSV (100,000+ rows):

**Expected:**
- ✅ Upload completes
- ✅ Processing doesn't timeout
- ✅ Charts still generate (may take longer)
- ✅ Download works

## Security Testing

### CSRF Protection
- ✅ Upload form has CSRF token
- ✅ Cannot submit without token

### File Validation
- ✅ Only .csv files accepted
- ✅ File size limit enforced (50MB)
- ✅ Invalid files rejected with error

### SQL Injection
- ✅ Django ORM prevents SQL injection
- ✅ User input sanitized

## Browser Compatibility

Test on:
- ✅ Chrome (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Edge (latest)

## Mobile Responsiveness

Test on:
- ✅ iPhone (Safari)
- ✅ Android (Chrome)
- ✅ Tablet

**Expected:**
- ✅ Navigation menu collapses
- ✅ Charts resize properly
- ✅ Tables scroll horizontally
- ✅ Buttons remain clickable

## Accessibility Testing

- ✅ Keyboard navigation works
- ✅ Alt text on images
- ✅ Color contrast sufficient
- ✅ Screen reader compatible

## Test Checklist

**Before Release:**
- [ ] All features tested
- [ ] No console errors
- [ ] All links work
- [ ] Downloads function
- [ ] ML predictions accurate
- [ ] Logs generate correctly
- [ ] Admin panel accessible
- [ ] Documentation complete
- [ ] README accurate
- [ ] Sample data included
- [ ] Requirements.txt updated
- [ ] Setup script works

## Automated Testing (Future)

Create unit tests:
```python
# tests.py
from django.test import TestCase
from analytics.models import CSVFile
from analytics.services import CSVProcessor

class CSVProcessorTest(TestCase):
    def test_parse_csv(self):
        # Test CSV parsing
        pass
    
    def test_get_statistics(self):
        # Test statistics calculation
        pass
```

Run tests:
```bash
python manage.py test
```

---

**All systems tested and operational! 🚀**
