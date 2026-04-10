$base = "http://127.0.0.1:8000"

function Invoke-Api {
    param(
        [string]$Method,
        [string]$Url,
        [object]$Body = $null,
        [hashtable]$Headers = $null
    )

    $params = @{
        Method = $Method
        Uri = $Url
        UseBasicParsing = $true
    }

    if ($Headers) {
        $params.Headers = $Headers
    }

    if ($null -ne $Body) {
        $params.ContentType = "application/json"
        $params.Body = ($Body | ConvertTo-Json -Depth 10)
    }

    try {
        $resp = Invoke-WebRequest @params
        $content = $resp.Content
        $json = $null
        if ($content) {
            try { $json = $content | ConvertFrom-Json } catch {}
        }

        return [PSCustomObject]@{
            ok = $true
            status = [int]$resp.StatusCode
            json = $json
            raw = $content
        }
    }
    catch {
        $status = 0
        $content = $null

        if ($_.Exception.Response) {
            $status = [int]$_.Exception.Response.StatusCode.value__
            $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
            $content = $reader.ReadToEnd()
            $reader.Close()
        }

        $json = $null
        if ($content) {
            try { $json = $content | ConvertFrom-Json } catch {}
        }

        return [PSCustomObject]@{
            ok = $false
            status = $status
            json = $json
            raw = $content
        }
    }
}

$results = New-Object System.Collections.Generic.List[Object]

function Add-Test {
    param(
        [string]$Name,
        [int]$Expected,
        [object]$Resp
    )

    $detail = $null
    if ($Resp.json -and $Resp.json.PSObject.Properties.Name -contains "detail") {
        $detail = [string]$Resp.json.detail
    }

    $results.Add([PSCustomObject]@{
        test = $Name
        expected = $Expected
        actual = [int]$Resp.status
        pass = ([int]$Resp.status -eq $Expected)
        detail = $detail
    }) | Out-Null
}

$seed = "{0}_{1}" -f (Get-Date -Format "yyyyMMddHHmmss"), (Get-Random -Minimum 1000 -Maximum 9999)
$adminEmail = "admin_$seed@example.com"
$clientEmail = "client_$seed@example.com"
$tempEmail = "temp_$seed@example.com"
$pwd = "StrongPass123"

$health = Invoke-Api -Method "GET" -Url "$base/"
Add-Test -Name "GET /" -Expected 200 -Resp $health

$adminRegisterBody = @{
    first_name = "Admin"
    last_name = "User"
    email = $adminEmail
    phone = "+15551230001"
    city = "Tunis"
    age = 35
    type = "admin"
    password = $pwd
}
$regAdmin = Invoke-Api -Method "POST" -Url "$base/register" -Body $adminRegisterBody
Add-Test -Name "POST /register (admin)" -Expected 201 -Resp $regAdmin

$clientRegisterBody = @{
    first_name = "Client"
    last_name = "User"
    email = $clientEmail
    phone = "+15551230002"
    city = "Sousse"
    age = 25
    type = "client"
    password = $pwd
}
$regClient = Invoke-Api -Method "POST" -Url "$base/register" -Body $clientRegisterBody
Add-Test -Name "POST /register (client)" -Expected 201 -Resp $regClient

$dupAdmin = Invoke-Api -Method "POST" -Url "$base/register" -Body $adminRegisterBody
Add-Test -Name "POST /register duplicate email" -Expected 400 -Resp $dupAdmin

$loginAdmin = Invoke-Api -Method "POST" -Url "$base/login" -Body @{ email = $adminEmail; password = $pwd }
Add-Test -Name "POST /login (admin)" -Expected 200 -Resp $loginAdmin

$loginClient = Invoke-Api -Method "POST" -Url "$base/login" -Body @{ email = $clientEmail; password = $pwd }
Add-Test -Name "POST /login (client)" -Expected 200 -Resp $loginClient

$loginWrong = Invoke-Api -Method "POST" -Url "$base/login" -Body @{ email = $adminEmail; password = "WrongPassword" }
Add-Test -Name "POST /login wrong password" -Expected 401 -Resp $loginWrong

$adminToken = $null
$clientToken = $null
if ($loginAdmin.json) { $adminToken = $loginAdmin.json.access_token }
if ($loginClient.json) { $clientToken = $loginClient.json.access_token }

$adminHeaders = $null
$clientHeaders = $null
if ($adminToken) { $adminHeaders = @{ Authorization = "Bearer $adminToken" } }
if ($clientToken) { $clientHeaders = @{ Authorization = "Bearer $clientToken" } }

$usersNoAuth = Invoke-Api -Method "GET" -Url "$base/users"
Add-Test -Name "GET /users (no token)" -Expected 401 -Resp $usersNoAuth

$usersClient = Invoke-Api -Method "GET" -Url "$base/users" -Headers $clientHeaders
Add-Test -Name "GET /users (client token)" -Expected 403 -Resp $usersClient

$usersAdmin = Invoke-Api -Method "GET" -Url "$base/users" -Headers $adminHeaders
Add-Test -Name "GET /users (admin token)" -Expected 200 -Resp $usersAdmin

$adminId = $null
$clientId = $null
if ($regAdmin.json) { $adminId = [int]$regAdmin.json.id }
if ($regClient.json) { $clientId = [int]$regClient.json.id }

$updateClientSelf = Invoke-Api -Method "PUT" -Url "$base/users/$clientId" -Headers $clientHeaders -Body @{ city = "Monastir"; age = 26 }
Add-Test -Name "PUT /users/{id} (client updates self)" -Expected 200 -Resp $updateClientSelf

$updateAdminByClient = Invoke-Api -Method "PUT" -Url "$base/users/$adminId" -Headers $clientHeaders -Body @{ city = "Denied" }
Add-Test -Name "PUT /users/{id} (client updates admin)" -Expected 403 -Resp $updateAdminByClient

$tempRegisterBody = @{
    first_name = "Temp"
    last_name = "Delete"
    email = $tempEmail
    phone = "+15551230003"
    city = "Mahdia"
    age = 22
    type = "client"
    password = $pwd
}
$regTemp = Invoke-Api -Method "POST" -Url "$base/register" -Body $tempRegisterBody
Add-Test -Name "POST /register (temp client)" -Expected 201 -Resp $regTemp

$tempId = $null
if ($regTemp.json) { $tempId = [int]$regTemp.json.id }

$deleteTempByAdmin = Invoke-Api -Method "DELETE" -Url "$base/users/$tempId" -Headers $adminHeaders
Add-Test -Name "DELETE /users/{id} (admin deletes temp)" -Expected 200 -Resp $deleteTempByAdmin

$deleteTempAgain = Invoke-Api -Method "DELETE" -Url "$base/users/$tempId" -Headers $adminHeaders
Add-Test -Name "DELETE /users/{id} missing user" -Expected 404 -Resp $deleteTempAgain

$statsCount = Invoke-Api -Method "GET" -Url "$base/stats/count"
Add-Test -Name "GET /stats/count" -Expected 200 -Resp $statsCount

$statsAvg = Invoke-Api -Method "GET" -Url "$base/stats/average-age"
Add-Test -Name "GET /stats/average-age" -Expected 200 -Resp $statsAvg

$statsTop = Invoke-Api -Method "GET" -Url "$base/stats/top-cities"
Add-Test -Name "GET /stats/top-cities" -Expected 200 -Resp $statsTop

$passed = @($results | Where-Object { $_.pass -eq $true }).Count
$failed = @($results | Where-Object { $_.pass -eq $false }).Count

$output = [PSCustomObject]@{
    summary = [PSCustomObject]@{
        total_tests = $results.Count
        passed = $passed
        failed = $failed
        admin_user_id = $adminId
        client_user_id = $clientId
        stats_count_value = if ($statsCount.json) { $statsCount.json.count } else { $null }
        stats_average_age_value = if ($statsAvg.json) { $statsAvg.json.average_age } else { $null }
        stats_top_cities_items = if ($statsTop.json -and $statsTop.json.top_cities) { @($statsTop.json.top_cities).Count } else { 0 }
        seed = $seed
    }
    tests = $results
}

$output | ConvertTo-Json -Depth 8
