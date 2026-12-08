output "alb_dns_name" {
  description = "Public URL of the Application Load Balancer"
  value       = "http://${aws_lb.main.dns_name}"
}

output "app_url" {
  description = "Custom HTTPS domain URL for SnapLink"
  value       = "https://url-shortener.nahidahmed.co.uk"
}
