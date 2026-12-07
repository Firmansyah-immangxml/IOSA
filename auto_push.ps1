
$ErrorActionPreference = "Continue"

# ==========================================
# IOSA AUTO PUSH SYSTEM
# ==========================================

$RepoPath = "C:\IOSA"
$Branch = "main"
$Interval = 10
$StableSeconds = 5

$LogDirectory = Join-Path $env:LOCALAPPDATA "IOSA"
$LogFile = Join-Path $LogDirectory "auto_push.log"

New-Item -ItemType Directory -Path $LogDirectory -Force | Out-Null

function Write-Log {
    param([string]$Message)

    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$Timestamp] $Message"
}

function Invoke-Git {
    param([string[]]$Arguments)

    $Output = @(& git @Arguments 2>&1 | ForEach-Object { "$_" })
    $ExitCode = $LASTEXITCODE

    foreach ($Line in $Output) {
        if ($Line.Trim()) {
            Write-Log "GIT: $Line"
        }
    }

    return [PSCustomObject]@{
        Output = $Output
        ExitCode = $ExitCode
    }
}

try {
    Set-Location $RepoPath

    Write-Log "=========================================="
    Write-Log "IOSA AUTO PUSH DIMULAI"
    Write-Log "Repository: $RepoPath"
    Write-Log "Branch: $Branch"
    Write-Log "=========================================="

    $GitCheck = Invoke-Git -Arguments @("--version")

    if ($GitCheck.ExitCode -ne 0) {
        throw "Git tidak dapat dijalankan."
    }

    while ($true) {

        try {
            $Status = Invoke-Git -Arguments @("status", "--porcelain")

            if ($Status.ExitCode -ne 0) {
                Write-Log "Gagal memeriksa status repository."
                Start-Sleep -Seconds $Interval
                continue
            }

            if ($Status.Output.Count -gt 0) {

                Write-Log "Perubahan terdeteksi."
                Start-Sleep -Seconds $StableSeconds

                $Status = Invoke-Git -Arguments @("status", "--porcelain")

                if ($Status.ExitCode -eq 0 -and $Status.Output.Count -gt 0) {

                    $Add = Invoke-Git -Arguments @("add", "-A")

                    if ($Add.ExitCode -eq 0) {

                        $Diff = Invoke-Git -Arguments @("diff", "--cached", "--quiet")

                        if ($Diff.ExitCode -eq 1) {

                            $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                            $Commit = Invoke-Git -Arguments @(
                                "commit",
                                "-m",
                                "IOSA Auto Update: $Timestamp"
                            )

                            if ($Commit.ExitCode -eq 0) {
                                Write-Log "Commit berhasil."
                            }
                            else {
                                Write-Log "Commit gagal."
                            }
                        }
                        elseif ($Diff.ExitCode -gt 1) {
                            Write-Log "Gagal memeriksa perubahan staged."
                        }
                    }
                    else {
                        Write-Log "Git add gagal."
                    }
                }
            }

            # Periksa apakah ada commit lokal yang belum dikirim.
            $RemoteCheck = Invoke-Git -Arguments @(
                "rev-parse",
                "--verify",
                "origin/$Branch"
            )

            if ($RemoteCheck.ExitCode -eq 0) {

                $Ahead = Invoke-Git -Arguments @(
                    "rev-list",
                    "--count",
                    "origin/$Branch..HEAD"
                )

                if ($Ahead.ExitCode -eq 0) {

                    $Count = 0

                    if ($Ahead.Output.Count -gt 0) {
                        [int]::TryParse(
                            $Ahead.Output[-1].Trim(),
                            [ref]$Count
                        ) | Out-Null
                    }

                    if ($Count -gt 0) {

                        Write-Log "Mengirim $Count commit ke GitHub."

                        $Push = Invoke-Git -Arguments @(
                            "push",
                            "origin",
                            $Branch
                        )

                        if ($Push.ExitCode -eq 0) {
                            Write-Log "PUSH BERHASIL."
                        }
                        else {
                            Write-Log "PUSH GAGAL. Akan dicoba kembali."
                        }
                    }
                }
            }
            else {
                Write-Log "Remote origin/$Branch belum ditemukan."
            }
        }
        catch {
            Write-Log "ERROR LOOP: $($_.Exception.Message)"
        }

        Start-Sleep -Seconds $Interval
    }
}
catch {
    Write-Log "FATAL ERROR: $($_.Exception.Message)"
}
