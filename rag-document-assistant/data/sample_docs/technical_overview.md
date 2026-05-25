# Technical Overview

## Architecture

Our platform is a microservices architecture deployed on Kubernetes.
Services communicate via gRPC for internal calls and REST for external APIs.

## Data Stack

We use PostgreSQL for transactional data, ClickHouse for analytics, and
Apache Kafka for event streaming. Our data warehouse is built on Snowflake
with dbt for transformations.

## Security

All services authenticate via OAuth 2.0. Data at rest is encrypted with AES-256.
Communication between services uses mTLS.
