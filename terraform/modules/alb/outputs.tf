output "alb_dns_name" {
  value = aws_lb.main.dns_name
}

output "tg_frontend_arn" {
  value = aws_lb_target_group.frontend.arn
}

output "tg_api_arn" {
  value = aws_lb_target_group.api.arn
}

output "tg_finance_arn" {
  value = aws_lb_target_group.finance.arn
}
