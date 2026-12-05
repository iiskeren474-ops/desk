# Module: vpc

Provisions `karya-vpc` (`10.50.0.0/16`) across two Availability Zones with Public, Private App, and Isolated Database subnets.

## Requirements Checklist
- Public subnets route `0.0.0.0/0` to Internet Gateway (`karya-igw`).
- Private subnets must route outbound `0.0.0.0/0` through NAT Gateway (`karya-nat`) so EKS worker nodes can pull container images and communicate with AWS APIs.
- Isolated subnets remain strictly disconnected from internet routes.
