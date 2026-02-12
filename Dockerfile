ARG BUILD_FROM
FROM $BUILD_FROM

# Install Python and Pip
RUN apk add --no-cache python3 py3-pip

# Copy App
COPY . /app
WORKDIR /app

# Install Requirements
RUN pip3 install --break-system-packages -r requirements.txt

# Run Script
RUN chmod a+x run.sh
CMD [ "./run.sh" ]