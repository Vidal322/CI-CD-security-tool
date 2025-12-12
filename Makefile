.PHONY: semgrep trivy trivy-docker-image

# Run semgrep locally in docker (scans project dir mounted into /src)
semgrep:
	docker run --rm -v $(CURDIR):/src semgrep/semgrep:latest semgrep scan --config=.semgrep.yaml --json -o /src/semgrep-report.json /src || true

trivy:
	docker pull aquasec/trivy:latest
	docker run --rm -v $(CURDIR):/src aquasec/trivy:latest fs --severity HIGH,CRITICAL --exit-code 1 /src

trivy-docker-image:
	docker build -t app-test .
	docker run --rm aquasec/trivy:latest image --severity HIGH,CRITICAL --exit-code 1 app-test
