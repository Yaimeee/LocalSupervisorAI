# Conexión al tenant Microsoft 365 para alimentar `./workspace`

Este proyecto **no se conecta directamente** al tenant desde `supervisor.py`. El flujo actual espera evidencia técnica ya exportada en `./workspace`, y luego genera:
- `./out/findings.json`
- `./out/risk.json`
- `./out/report.md`

## 1) Preparación en estación de auditoría

Instala módulos de PowerShell (ejecutar como administrador cuando aplique):

```powershell
Install-Module Microsoft.Graph -Scope CurrentUser
Install-Module ExchangeOnlineManagement -Scope CurrentUser
Install-Module Microsoft.Online.SharePoint.PowerShell -Scope CurrentUser
Install-Module MicrosoftTeams -Scope CurrentUser
```

> Para Purview / Compliance y algunos cmdlets de Defender/Intune, puede requerirse módulo adicional o permisos RBAC específicos.

## 2) Conectarse al tenant (cuenta autorizada)

```powershell
# Graph (scopes de ejemplo, ajustar según política)
Connect-MgGraph -Scopes "AuditLog.Read.All","Directory.Read.All","Policy.Read.All","SecurityEvents.Read.All","DeviceManagementConfiguration.Read.All","DeviceManagementManagedDevices.Read.All"

# Exchange Online
Connect-ExchangeOnline

# SharePoint Online Admin (cambiar tenant)
Connect-SPOService -Url https://<tenant>-admin.sharepoint.com

# Compliance / Purview (si aplica)
Connect-IPPSSession
```

## 3) Exportar evidencia mínima recomendada a `./workspace`

Guarda salidas en JSON/CSV/TXT para que Parser y Risk las procesen.

```powershell
# Entra ID / Graph
Get-MgPolicyIdentitySecurityDefaultEnforcementPolicy | ConvertTo-Json -Depth 10 | Out-File .\workspace\entra_security_defaults.json
Get-MgPolicyConditionalAccessPolicy | ConvertTo-Json -Depth 20 | Out-File .\workspace\entra_conditional_access.json
Get-MgUser -Top 200 | Select-Object Id,UserPrincipalName,AccountEnabled | Export-Csv .\workspace\entra_users.csv -NoTypeInformation

# Exchange Online
Get-TransportConfig | Format-List * | Out-File .\workspace\exo_transport_config.txt
Get-HostedContentFilterPolicy | Format-List * | Out-File .\workspace\exo_antispam_policies.txt
Get-AntiPhishPolicy | Format-List * | Out-File .\workspace\exo_antiphish_policies.txt

# SharePoint / OneDrive
Get-SPOTenant | Format-List * | Out-File .\workspace\spo_tenant_config.txt

# Purview DLP (ejemplo)
Get-DlpCompliancePolicy | Format-List * | Out-File .\workspace\purview_dlp_policies.txt

# Intune (Graph)
Get-MgDeviceManagementDeviceCompliancePolicy | ConvertTo-Json -Depth 20 | Out-File .\workspace\intune_compliance_policies.json

# Defender (según licenciamiento/API disponible)
# Exportes equivalentes a alertas/configuraciones a .\workspace\defender_*.json
```

## 4) Ejecutar el supervisor local

```bash
python supervisor.py
```

## 5) Resultado

Revisa:
- `./out/findings.json`
- `./out/risk.json`
- `./out/report.md`

## Notas

- Si faltan permisos o datos, el reporte indicará "información no disponible" y listará requerimientos faltantes.
- Para automatización completa (conexión + export + ejecución), se recomienda un script externo de recolección que deposite artefactos en `./workspace` antes de ejecutar el supervisor.
