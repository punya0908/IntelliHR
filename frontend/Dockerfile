# Use official slim Node image
FROM node:18-alpine

WORKDIR /app

# Copy package descriptors
COPY package.json ./

# Install npm dependencies
RUN npm install

# Copy source tree
COPY . .

# Expose Vite standard port
EXPOSE 5173

# Execute dev server listening on all network interfaces
CMD ["npm", "run", "dev", "--", "--host"]
