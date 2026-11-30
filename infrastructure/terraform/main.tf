resource "aws_instance" "fleetops" {
  ami                    = var.ami
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  vpc_security_group_ids = var.security_group_ids
  private_ip             = var.private_ip
  key_name               = var.key_name
  tags                   = var.tags

  lifecycle {
    prevent_destroy = true
  }
}
