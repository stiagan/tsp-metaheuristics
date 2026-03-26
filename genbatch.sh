#!/usr/bin/env bash

# ============================================================================
# Batch Instance Generator for TSP Experiments
# ============================================================================
# Usage:
#   ./genbatch.sh [OPTIONS]
#   Detects virtual environments named .venv or venv.
#   Using any other name for a virtual environment is a mental disorder tbh.
#
# Format options:
#   N        - Generate N-city uniform instance
#   Nu       - Generate N-city uniform instance, explicit
#   Nc       - Generate N-city clustered instance (4 clusters 60 std is default)
#   Nuc      - Generate both uniform and clustered for N cities
#   Ncu      - Same as Nuc, order does not matter
#   Nc3      - Generate N-city clustered with 3 clusters
#   Nc5s80   - Generate N-city clustered with 5 clusters, std=80
#   Nuc4s100 - Generate N-city for both types, use 4 clusters, std=100 for clustered
#   Nc4s100u - Generate N-city for both types, use 4 clusters, std=100 for clustered, order does not matter
#
# Examples:
#   ./genbatch.sh 10 20 30            # 3 uniform instances
#   ./genbatch.sh 10uc 20uc           # 10u, 10c, 20u, 20c
#   ./genbatch.sh 50c4 100c6          # 50-city 4-cluster, 100-city 6-cluster
#   ./genbatch.sh 30c4s100            # 30-city 4-cluster std=100
#   ./genbatch.sh 20uc4s100 50uc6s120 # Both types with custom config
#
# Options:
#   --clear          Clear instance configurations first. A fresh start
#   --seed N         Base seed (default: random)
#   --seed-step N    Seed increment per instance (default: 10)
#   --no-visuals     Disable plot generation
#   --help           Show this help
# ============================================================================

BASE_SEED=$RANDOM
SEED_STEP=10
ENABLE_VISUALS="true"
CLEAR_FIRST="false"
SILENT_MODE="false"
DEFAULT_CLUSTERS=4
DEFAULT_STD=60

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

show_help() {
    sed -n '3,35p' "$0"
}

log_info() {
    if [ "$SILENT_MODE" = "false" ]; then
        echo -e "${BLUE}[INFO]${NC} $1"
    fi
}

log_success() {
    if [ "$SILENT_MODE" = "false" ]; then
        echo -e "${GREEN}[SUCCESS]${NC} $1"
    fi
}

log_warn() {
    if [ "$SILENT_MODE" = "false" ]; then
        echo -e "${YELLOW}[WARNING]${NC} $1"
    fi
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

parse_spec() {
    local spec=$1
    local n=""
    local modes=""
    local clusters="$DEFAULT_CLUSTERS"
    local std="$DEFAULT_STD"
    
    n=$(echo "$spec" | grep -o '^[0-9]\+')
    
    if [ -z "$n" ]; then
        log_error "Invalid spec: $spec (no number found)"
        return 1
    fi
    
    modes=$(echo "$spec" | sed "s/^$n//" | grep -o '^[uc]\+')
    
    if [ -z "$modes" ]; then
        modes="u"
    fi
    
    if [[ "$spec" =~ c([0-9]+) ]]; then
        clusters="${BASH_REMATCH[1]}"
    fi
    
    if [[ "$spec" =~ s([0-9]+) ]]; then
        std="${BASH_REMATCH[1]}"
    fi
    
    echo "$n|$modes|$clusters|$std"
}

generate_instance() {
    local n=$1
    local mode=$2
    local seed=$3
    local clusters=$4
    local std=$5
    
    local cmd="python3 experiments/generate_instances.py --n $n --mode $mode --seed $seed"
    
    if [ "$mode" = "clustered" ]; then
        cmd="$cmd --clusters $clusters --cluster-std $std"
    fi
    
    if [ "$ENABLE_VISUALS" = "false" ]; then
        cmd="$cmd --disable-visuals"
    fi
    
    if [ "$SILENT_MODE" = "true" ]; then
        cmd="$cmd > /dev/null 2>&1"
    fi
    
    log_info "Generating: n=$n, mode=$mode, seed=$seed"
    if [ "$mode" = "clustered" ]; then
        log_info "clusters=$clusters, std=$std"
    fi
    
    eval "$cmd"
    
    if [ $? -eq 0 ]; then
        log_success "Generated: tsp_${n}_${mode}_seed${seed}"
    else
        log_error "Failed to generate instance"
        return 1
    fi
}

activate_venv() {
    if [ -d ".venv" ] && [ -f ".venv/bin/activate" ]; then
        log_info "Activating virtual environment: .venv"
        source .venv/bin/activate
        return 0
    elif [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
        log_info "Activating virtual environment: venv"
        source venv/bin/activate
        return 0
    fi
    
    log_warn "No virtual environment found (checked: .venv, venv)"
    return 1
}

clear_instances() {
    log_warn "Clearing existing instances..."
    
    rm -f ./config/instances/*.json
    
    if [ -d "./config/instances/figures" ]; then
        rm -f ./config/instances/figures/*
    fi
    
    log_success "Cleared config/instances/"
}

SPECS=()
while [[ $# -gt 0 ]]; do
    case $1 in
        --clear)
            CLEAR_FIRST="true"
            shift
            ;;
        --seed)
            BASE_SEED="$2"
            shift 2
            ;;
        --seed-step)
            SEED_STEP="$2"
            shift 2
            ;;
        --no-visuals)
            ENABLE_VISUALS="false"
            shift
            ;;
        --silent)
            SILENT_MODE="true"
            shift
            ;;
        --help|-h)
            show_help
            exit 0
            ;;
        -*)
            log_error "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
        *)
            SPECS+=("$1")
            shift
            ;;
    esac
done

if [ ${#SPECS[@]} -eq 0 ]; then
    log_error "No size specifications provided"
    echo ""
    show_help
    exit 1
fi

activate_venv

if [ "$CLEAR_FIRST" = "true" ]; then
    clear_instances
    if [ "$SILENT_MODE" = "false" ]; then
        echo ""
    fi
fi

if [ "$SILENT_MODE" = "false" ]; then
    echo "Batch Instance Generation"
fi
log_info "Base seed: $BASE_SEED"
log_info "Seed step: $SEED_STEP"
log_info "Visuals: $ENABLE_VISUALS"
log_info "Specs: ${SPECS[*]}"
if [ "$SILENT_MODE" = "false" ]; then
    echo ""
fi

INSTANCE_COUNT=0
CURRENT_SEED=$BASE_SEED

for spec in "${SPECS[@]}"; do
    parsed=$(parse_spec "$spec")
    if [ $? -ne 0 ]; then
        continue
    fi
    
    IFS='|' read -r n modes clusters std <<< "$parsed"
    
    echo "============================"
    log_info "Processing spec: $spec => n=$n, modes=$modes"
    if [ "$SILENT_MODE" = "false" ]; then
        echo ""
    fi
    
    if [[ "$modes" == *"u"* ]]; then
        generate_instance "$n" "uniform" "$CURRENT_SEED" "$clusters" "$std"
        CURRENT_SEED=$((CURRENT_SEED + SEED_STEP))
        INSTANCE_COUNT=$((INSTANCE_COUNT + 1))
        if [ "$SILENT_MODE" = "false" ]; then
            echo ""
        fi
    fi
    
    if [[ "$modes" == *"c"* ]]; then
        generate_instance "$n" "clustered" "$CURRENT_SEED" "$clusters" "$std"
        CURRENT_SEED=$((CURRENT_SEED + SEED_STEP))
        INSTANCE_COUNT=$((INSTANCE_COUNT + 1))
        if [ "$SILENT_MODE" = "false" ]; then
            echo ""
        fi
    fi
done

log_success "Generated $INSTANCE_COUNT instances"
log_info "Next available seed: $CURRENT_SEED"
if [ "$SILENT_MODE" = "false" ]; then
    echo ""
fi