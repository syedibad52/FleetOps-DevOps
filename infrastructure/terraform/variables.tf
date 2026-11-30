variable "ami" {
  type = string
}

variable "instance_type" {
  type = string
}

variable "subnet_id" {
  type = string
}

variable "security_group_ids" {
  type = list(string)
}

variable "private_ip" {
  type = string
}

variable "key_name" {
  type    = string
  default = null
}

variable "tags" {
  type = map(string)
}
