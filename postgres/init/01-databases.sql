CREATE DATABASE metabase;
CREATE DATABASE paperless;
-- proxmox-lab's Terraform state (backend pg) and Semaphore's data; their roles and passwords come
-- back from globals.sql in the nightly dump (or 1Password: proxmox-terraform-state, homelab-semaphore)
CREATE DATABASE terraform;
CREATE DATABASE semaphore;
