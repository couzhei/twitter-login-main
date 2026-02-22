# Twitter-Login API

A FastAPI-based authentication and post management service with MongoDB and Kafka integration.

## Requirements

* [Docker Compose](https://docs.docker.com/compose/install/)
* [UV](https://docs.astral.sh/uv/getting-started/installation/#installing-uv)

## First Run

1. Download the repository (or clone 🌱) and `cd` into it.
2. Copy the `.env.example` file to `.env` and fill in the required fields
3. Run `docker compose up -d --build` to run (and download🌐) the stack.
4. Go to [`localhost:8888/docs`](http://localhost:8888/docs) and interact with the API.

### Troubleshooting
If you log `worker`(`consumer`) container for the first time using `docker compose logs -f worker`, it will show:
```bash
2025-01-07 01:24:58 2025-01-06 21:54:58,566 - __main__ - ERROR - ERROR: KafkaError{code=UNKNOWN_TOPIC_OR_PART,val=3,str="Subscribed topic not available: twitter_login_requests: Broker: Unknown topic or partition"}
```
That is fine, it will be working fine after you attempt to login at least once, I believe it is because the topic has not yet been created. The typical working output is something like this:
```bash
2025-01-07 01:25:15 2025-01-06 21:55:15,572 - __main__ - INFO - Waiting for messages...
2025-01-07 01:25:15 2025-01-06 21:55:15,612 - __main__ - INFO - Assigned to twitter_login_requests, partition 0
2025-01-07 01:25:15 2025-01-06 21:55:15,766 - __main__ - INFO - Consumed event from topic twitter_login_requests: key = credentials value = {"task_id": "ede33101-271e-407a-a326-0fa41b678d24", "username": "user@example.com", "password": "$argon2id$v=19$m=65536,t=3,p=4$EUyc+3+iXfC2Ziwia4wjNg$hzcncYHUcjin3tdK+OihYMpMcBPVQzTbyYAgt/s3oX8"}
2025-01-07 01:25:15 2025-01-06 21:55:15,766 - __main__ - INFO - Consumed event from topic twitter_login_requests: key = credentials value = {"task_id": "d8354770-aa96-4803-b348-3b255f7ea118", "username": "user@example.com", "password": "$argon2id$v=19$m=65536,t=3,p=4$EUyc+3+iXfC2Ziwia4wjNg$hzcncYHUcjin3tdK+OihYMpMcBPVQzTbyYAgt/s3oX8"}
2025-01-07 01:25:16 2025-01-06 21:55:16,766 - __main__ - INFO - Waiting for messages...
2025-01-07 01:25:17 2025-01-06 21:55:17,767 - __main__ - INFO - Waiting for messages...
2025-01-07 01:25:18 2025-01-06 21:55:18,767 - __main__ - INFO - Waiting for messages...
```



# Project Outline

```
+---------------------------------------------------------------------------+
|                               GitLab CI/CD Pipeline                       |
+---------------------------------------------------------------------------+
|                                                                           |
|   +----------------------------- Docker Compose -----------------------+  |
|   |                                                                    |  |
|   |   +----------------+          +----------------------+             |  |
|   |   |                |          |       FastAPI        |             |  |
|   |   |    Client      | <------> |     Application      |--+          |  |
|   |   | (Browser/App)  |          |        ASGI          |  |          |  |
|   |   |                |          |      Producer        |  |          |  |
|   |   +----------------+          +----------------------+  |          |  |
|   |                               |              |          |          |  |
|   |                               v              v         Pub         |  |
|   |            +------------------+    +----------------+   |          |  |
|   |            |                  |    |                |   |          |  |
|   |            |     MongoDB      |    |     Redis      |   |          |  |
|   |            |   (Beanie ODM)   |    | Rate Limiting/ |   |          |  |
|   |            |                  |    |Token Blacklist |   |          |  |
|   |            +------------------+    +----------------+   |          |  |
|   |                                                         |          |  |
|   |                                                         v          |  |
|   |            +--------------------+           +--------------------+ |  |
|   |            |   Python Module    |<----sub---|      Kafka         | |  |
|   |            |    (Consumer)      |           |  (Event Logging)   | |  |
|   |            +--------------------+           +--------------------+ |  |
|   |                                                                    |  |
|   +--------------------------------------------------------------------+  |
|                                                                           |
+---------------------------------------------------------------------------+
```
## Phase 1: Project Setup and API Design

### Understanding Requirements
- [x] The core functionality revolves around a FastAPI application handling user authentication and posting something like Twitter.
- [x] Data persistence will be managed using MongoDB, leveraging Beanie as the ODM.
- [x] Message passing will be implemented using Apache Kafka.
- [x] Ensure correctness and functionality of the FastAPI route.
- [x] Effective database design and using Beanie.
- [x] Authentication using JWT (JSON Web Token).

### API Design (OpenAPI/Swagger)
- [x] Define paths:
  - `/auth/access-token`: Handles user login and JWT issuance.
  - `/posts/`: Handles CRUD operations for posts.
  - `/users/`: Handles CRUD operations for users.
- [x] Specify request and response schemas using JSON Schema, ensuring data validation.
- Consider aspects like:
  - [x] Pagination,
  - [ ] Sorting, and
  - [ ] Filtering for scalability.

### Setting Up the Development Environment
- [x] Create a new project directory and initialize a virtual environment.
- [x] Install necessary packages:
  - FastAPI
  - Uvicorn (ASGI server)
  - Beanie (MongoDB ODM)
  - PyMongo (Python MongoDB driver)
  - argon2-cffi (for password hashing)
  - PyJWT (for JWT handling)
  - kafka-python (Kafka client)
  - Pytest (testing framework)
- [x] Establish a consistent project structure:
  - Organize code into modules for:
    - API routes (`routes`)
    - Services (`services`)
    - Data models (`models`)
    - Database interactions (`utils/database`)
    - Authentication (`utils/security`)

## Phase 2: Implementation

### Database Setup
- [x] Set up a MongoDB instance (local or cloud-based using MongoDB Atlas).
- [x] Define Beanie models for "Post" and "User," mapping them to MongoDB collections.

### Kafka Integration
- [x] Install and setup an Apache Kafka instance using Docker Image.

### Implement Models
- [x] Define Pydantic models for data models, including:
  - [x] Post: `title`, `content`, `author` (reference to User), `created_at`, etc.
  - [x] User: `email`, `password_hash`, `is_active`, etc.
  - [x] JWT token data: `user_id`, `expiration_time`, etc.

### Develop API Endpoints
- [x] Create FastAPI router functions:
  - [x] `/auth/access-token`: Handle user authentication, generate JWT on successful login.
  - [x] `/posts/`: Implement CRUD operations for posts using Beanie for database interactions.
  - [x] `/users/`: Implement CRUD operations for users using Beanie for database interactions.

### Error Handling
- [x] Implement mechanisms to handle various errors gracefully:
  - [x] Database errors
  - [x] Authentication errors
  - [x] Invalid input data

### Logging
- [x] Integrate logging for debugging and monitoring.

## Phase 3: Testing and Validation

### Unit Testing
- [x] Focus on testing individual functions, components, and Beanie interactions.

### Integration Testing
- [ ] Test API endpoints against MongoDB using Beanie, ensuring correct data flow and system behavior.


### Manual Testing
- [ ] Explore edge cases and ensure the application's usability.

## Phase 4: Deployment and Monitoring

### Dockerize
- [x] Containerize the application using a Dockerfile, packaging dependencies and configurations.

### Deployment Platform
- [x] Select a suitable platform, considering scalability, cost, and ease of management. Options include cloud providers (AWS, Azure, Google Cloud) or container orchestration platforms (Kubernetes).

### Monitoring and Logging
- [ ] Set up tools to monitor performance, identify errors, and analyze user behavior.

### Continuous Integration and Continuous Delivery (CI/CD)
- [x] Implement a CI/CD pipeline to automate build, testing, and deployment processes, streamlining development workflows.



## Container Architecture
- Docker containerization
- Multi-stage builds for optimized images
- Docker Compose for service orchestration:
  - FastAPI application
  - MongoDB database
  - Redis cache
  - Apache Kafka

## API Features
- User authentication (login/register)
- Token management (access/refresh)
- User CRUD operations
- Post management
- Rate limiting protection
- Comprehensive error handling