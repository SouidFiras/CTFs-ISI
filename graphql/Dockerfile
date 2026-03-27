# Stage 1: Build the React Application
FROM node:18-alpine AS builder

WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
RUN npm run build

# Stage 2: Serve with Node.js
FROM node:18-alpine

WORKDIR /app

# Copy package.json and install PRODUCTION dependencies (express)
COPY package.json ./
RUN npm install --production

# Copy the server file
COPY server.js .

# Copy the built assets from the builder stage to 'dist' folder
COPY --from=builder /app/dist ./dist

EXPOSE 80

CMD ["node", "server.js"]