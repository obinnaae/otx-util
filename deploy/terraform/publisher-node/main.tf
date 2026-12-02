terraform {
  required_version = ">= 1.17.2, < 1.18.0"
  required_providers {
    helm = {
      source  = "hashicorp/helm"
      version = "3.3.0"
    }
  }
}

provider "helm" {
  kubernetes = {
    config_path    = var.kubeconfig
    config_context = var.kube_context
  }
}

variable "kubeconfig" {
  type        = string
  description = "Path to a publisher-managed kubeconfig; do not place credentials in tfvars."
}

variable "kube_context" {
  type        = string
  description = "Explicit publisher cluster context."
}

variable "namespace" {
  type        = string
  description = "Existing namespace with the publisher's SecretStore and policies."
  validation {
    condition     = can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$", var.namespace))
    error_message = "Use a valid Kubernetes namespace."
  }
}

variable "values_path" {
  type        = string
  description = "Reviewed chart values containing references only; never credential values."
}

resource "helm_release" "publisher_node" {
  name             = "publisher-node"
  namespace        = var.namespace
  chart            = abspath("${path.module}/../../../charts/opencheque")
  values           = [file(var.values_path)]
  create_namespace = false
  atomic           = true
  wait             = true
  timeout          = 600
  max_history      = 3
}

output "release" {
  value = helm_release.publisher_node.name
}
