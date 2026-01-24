# Using MockForgeBot API from Windows PowerShell

## The API is Working! ✅

Your connection is successful. The StatusCode 200 confirms the API is responding correctly.

## Better PowerShell Commands

### Option 1: Use curl.exe (Native curl)

Windows 10+ includes native `curl.exe`. Use it directly:

```powershell
# Get raw JSON response
curl.exe "http://192.100.60.104:8080/api/v1/fake/random"

# Pretty print JSON (if you have jq installed via chocolatey)
curl.exe "http://192.100.60.104:8080/api/v1/fake/random" | jq
```

### Option 2: Use Invoke-WebRequest with -UseBasicParsing

```powershell
# Get JSON content without parsing HTML
$response = Invoke-WebRequest -Uri "http://192.100.60.104:8080/api/v1/fake/random" -UseBasicParsing
$response.Content
```

### Option 3: Parse JSON in PowerShell

```powershell
# Get and parse JSON
$response = Invoke-WebRequest -Uri "http://192.100.60.104:8080/api/v1/fake/random" -UseBasicParsing
$json = $response.Content | ConvertFrom-Json

# Access the data
Write-Host "Country: $($json.country_name) ($($json.country_code))"
Write-Host "Name: $($json.data.full_name)"
Write-Host "Email: $($json.data.email)"
Write-Host "Phone: $($json.data.phone)"
Write-Host "Address: $($json.data.street_address)"
Write-Host "City: $($json.data.city), $($json.data.state_or_region)"
Write-Host "Postal Code: $($json.data.postal_code)"
```

### Option 4: Create a PowerShell Function

Add this to your PowerShell profile for easy access:

```powershell
function Get-RandomFakeProfile {
    param(
        [string]$Server = "192.100.60.104",
        [int]$Port = 8080,
        [int]$Seed = $null
    )
    
    $uri = "http://${Server}:${Port}/api/v1/fake/random"
    if ($Seed) {
        $body = @{ seed = $Seed } | ConvertTo-Json
        $response = Invoke-RestMethod -Uri $uri -Method Post -Body $body -ContentType "application/json"
    } else {
        $response = Invoke-RestMethod -Uri $uri -Method Get
    }
    
    return $response
}

# Usage:
$profile = Get-RandomFakeProfile
$profile.data.full_name
$profile.country_name
```

### Option 5: Use Invoke-RestMethod (Best for JSON APIs)

```powershell
# This automatically parses JSON
$profile = Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"

# Access properties directly
$profile.country_name
$profile.country_code
$profile.data.full_name
$profile.data.email
$profile.data.phone
```

## Quick Examples

### Get Random Country Profile
```powershell
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"
```

### Get Specific Country Profile
```powershell
$body = @{ country_code = "US" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake" -Method Post -Body $body -ContentType "application/json"
```

### Get Random Country with Seed (Deterministic)
```powershell
$body = @{ seed = 12345 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random" -Method Post -Body $body -ContentType "application/json"
```

### Batch Generate Multiple Profiles
```powershell
$profiles = @()
for ($i = 1; $i -le 5; $i++) {
    $profile = Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"
    $profiles += $profile
    Write-Host "Generated $i: $($profile.country_name) - $($profile.data.full_name)"
    Start-Sleep -Milliseconds 200
}

# Show summary
$profiles | Select-Object country_code, country_name, @{Name='Name';Expression={$_.data.full_name}} | Format-Table
```

## Formatting Output

### Pretty Print JSON
```powershell
$response = Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"
$response | ConvertTo-Json -Depth 10
```

### Export to CSV
```powershell
$profiles = @()
for ($i = 1; $i -le 10; $i++) {
    $p = Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"
    $profiles += [PSCustomObject]@{
        Country = $p.country_name
        Code = $p.country_code
        Name = $p.data.full_name
        Email = $p.data.email
        Phone = $p.data.phone
        City = $p.data.city
        Address = $p.data.street_address
        PostalCode = $p.data.postal_code
    }
    Start-Sleep -Milliseconds 200
}

$profiles | Export-Csv -Path "fake_profiles.csv" -NoTypeInformation
```

## All Available Endpoints

### 1. Random Country Profile
```powershell
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random"
```

### 2. Specific Country Profile
```powershell
$body = @{ country_code = "FR" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake" -Method Post -Body $body -ContentType "application/json"
```

### 3. Generate Credit Cards
```powershell
$body = @{ bin = "415231"; quantity = 5 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/gen" -Method Post -Body $body -ContentType "application/json"
```

### 4. Look up BIN Information
```powershell
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/bin/412236"
```

### 5. Generate IBANs
```powershell
$body = @{ country_codes = @("DE", "NL", "GB"); count = 2 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/iban" -Method Post -Body $body -ContentType "application/json"
```

### 6. Look up Country Information
```powershell
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/country/US"
```

## Troubleshooting

### If you get connection errors:
```powershell
# Test basic connectivity
Test-NetConnection -ComputerName 192.100.60.104 -Port 8080

# Check if server is reachable
ping 192.100.60.104
```

### If you get SSL/TLS errors:
```powershell
# Temporarily ignore SSL certificate errors (not recommended for production)
[System.Net.ServicePointManager]::ServerCertificateValidationCallback = {$true}
```

### If you need to use a proxy:
```powershell
$proxy = New-Object System.Net.WebProxy("http://proxy.example.com:8080")
$proxy.Credentials = [System.Net.CredentialCache]::DefaultCredentials
Invoke-RestMethod -Uri "http://192.100.60.104:8080/api/v1/fake/random" -Proxy $proxy
```

## Summary

✅ **Your API is working!** Use `Invoke-RestMethod` for the best experience with JSON APIs in PowerShell.
