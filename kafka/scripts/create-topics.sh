#!/usr/bin/env bash
set -euo pipefail

topics=(
  ecommerce.public.users
  ecommerce.public.brands
  ecommerce.public.categories
  ecommerce.public.products
  ecommerce.public.orders
  ecommerce.public.order_items
)

for topic in "${topics[@]}"; do
  docker compose exec kafka /opt/kafka/bin/kafka-topics.sh \
    --bootstrap-server kafka:9093 \
    --create \
    --if-not-exists \
    --topic "$topic" \
    --partitions 1 \
    --replication-factor 1

done
