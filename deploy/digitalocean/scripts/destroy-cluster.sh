#!/bin/bash
# Destroy DigitalOcean infrastructure
# Usage: ./destroy-cluster.sh [--confirm]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPLOY_DIR="$(dirname "$SCRIPT_DIR")"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Confirm destruction
confirm_destroy() {
    if [[ "${1:-}" != "--confirm" ]]; then
        log_warn "This will destroy all DigitalOcean resources!"
        log_warn "All data will be permanently deleted."
        echo ""
        read -p "Type 'destroy' to confirm: " confirmation
        if [[ "$confirmation" != "destroy" ]]; then
            log_info "Destruction cancelled"
            exit 0
        fi
    fi
}

# Destroy infrastructure
destroy_infrastructure() {
    log_info "Destroying infrastructure..."

    cd "$DEPLOY_DIR/terraform"

    # Check if state exists
    if [[ ! -f "terraform.tfstate" ]]; then
        log_warn "No Terraform state found. Nothing to destroy."
        exit 0
    fi

    # Destroy with auto-approve
    terraform destroy -auto-approve -var-file="terraform.tfvars"

    log_info "Infrastructure destroyed"
}

# Cleanup local files
cleanup_local() {
    log_info "Cleaning up local files..."

    cd "$DEPLOY_DIR/terraform"

    # Remove generated files
    rm -f kubeconfig-*.yaml
    rm -f tfplan
    rm -rf .terraform
    rm -f .terraform.lock.hcl

    log_info "Local files cleaned up"
}

# Main execution
main() {
    log_warn "=== INFRASTRUCTURE DESTRUCTION ==="
    echo ""

    confirm_destroy "${1:-}"
    destroy_infrastructure
    cleanup_local

    log_info "Destruction complete!"
}

main "$@"
