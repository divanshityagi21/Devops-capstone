# Least-privilege CI/CD secret policy for MediTrack
path "secret/data/capstone-divanshi/meditrack" {
  capabilities = ["read"]
}
path "secret/metadata/capstone-divanshi/meditrack" {
  capabilities = ["read"]
}
