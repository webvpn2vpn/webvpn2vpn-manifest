# WebVPN2VPN

把校园 WebVPN 变成自己的 VPN：**不需要额外 VPS，只需要一台内网主机**，借助学校 WebVPN 的 WebSocket 通道对外提供访问。

当前客户端面向湖南科技大学（HNUST）WebVPN，门户固定为 `webvpn.hnust.edu.cn`。

## 仓库

| 仓库 | 说明 |
| --- | --- |
| [webvpn2vpn-server](https://github.com/webvpn2vpn/webvpn2vpn-server) | 服务端（内网主机端）：Go 管理页 + sing-box VLESS over WebSocket 配置模板 |
| [webvpn2vpn-hnust-desktop](https://github.com/webvpn2vpn/webvpn2vpn-hnust-desktop) | 湖科大桌面客户端：Windows / macOS / Linux（.NET 10 + Avalonia 11） |
| [webvpn2vpn-hnust-android](https://github.com/webvpn2vpn/webvpn2vpn-hnust-android) | 湖科大 Android 客户端（基于 v2rayNG 2.4.7，GPL-3.0） |
| [webvpn2vpn-manifest](https://github.com/webvpn2vpn/webvpn2vpn-manifest) | 本仓库：项目介绍、文档与发布索引（manifest.xml） |

## 分享链接契约

三端统一使用以下格式（SR-01@r2）：

- 单设备：`webvpn2vpn://device?v=1&name=...&portal=...&host=...&port=...&path=...&uuid=...`
- 分组：`webvpn2vpn://group?v=1&name=...&devices=<base64url(JSON)>`

查询参数顺序固定，字段按 UTF-8 百分号编码；分组的 `devices` 为紧凑 JSON 数组的 base64url（无填充），键顺序固定为 `name,portal,host,port,path,uuid`。

## 发布索引

[manifest.xml](manifest.xml) 由 CI 定时（每天 UTC 03:00）聚合三个仓库的最新 Release 生成，包含产品版本、资产名、下载地址、大小与 SHA-256（来自各仓库 Release 的 `SHA256SUMS.txt`）。一键安装脚本读取该文件选择对应平台的资产。

索引结构：

```xml
<manifest generated="..." schema="1">
  <product id="server|android|desktop" repo="..." tag="..." published="...">
    <asset name="..." size="..." download="..." sha256="..." />
  </product>
</manifest>
```

## 许可

各仓库遵循各自的 LICENSE（服务端与桌面端 GPL-3.0，Android 客户端基于 v2rayNG 2.4.7 同样 GPL-3.0）。
