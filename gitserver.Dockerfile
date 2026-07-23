FROM node:alpine

# i. Install openssh, alongside git and tini
RUN apk add --no-cache tini git openssh

# ii. Set container work directory to /git-server/
WORKDIR /git-server/

# iv. Configure git user ssh, add authorized_keys, and adjust permissions
RUN adduser -D -g git git \
    && mkdir -p /home/git/.ssh \
    && touch /home/git/.ssh/authorized_keys \
    && chmod 700 /home/git/.ssh \
    && chmod 600 /home/git/.ssh/authorized_keys \
    && chown -R git:git /home/git/.ssh

# iv. Generate system-wide SSH host keys (required for the SSH server daemon to start)
RUN ssh-keygen -A

# iv. Turn off password authentication (Enforces SSH keys strictly)
RUN sed -i 's/#PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config \
    && sed -i 's/PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config

# Set up a bare repository directory inside the workspace
RUN mkdir -p /git-server/repos && git init --bare /git-server/repos/repository.git \
    && chown -R git:git /git-server/repos

# Open up standard SSH port 22 instead of port 3000
EXPOSE 22

# Start the SSH Daemon in the foreground
ENTRYPOINT ["tini", "--", "/usr/sbin/sshd", "-D"]