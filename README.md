# IsQueue - DOST Requirement Screening System

A comprehensive web application for Batangas State University students to submit DOST stipend requirements with automated screening using data structures and algorithms.

## Features

### For Students:
- **User Registration & Authentication**: Secure login/signup system
- **Requirement Submission**: Upload academic documents and grades
- **Real-time Queue Position**: Track position in stipend release or appeal queues
- **Algorithm Visualization**: See how the system processes submissions
- **Data Structure Demo**: Interactive visualization of dictionaries, lists, and queues
- **Campus Selection**: Choose from 11 Batangas State University campuses

### For Administrators:
- **Dashboard Overview**: Statistics on total students, queue sizes, and pending reviews
- **Queue Management**: Process stipend and appeal applications
- **Document Validation**: Review and validate uploaded documents
- **File Downloads**: Secure access to student-submitted files
- **Processing History**: Track processed applications

### Technical Features:
- **Data Structures Implementation**:
  - Dictionary: Stores student information (name, year, program, campus, subjects, grades)
  - List: Manages subjects and their corresponding grades
  - Queue: FIFO processing for stipend release and appeal queues
- **Algorithms Applied**:
  - Linear Search: Scans through subjects and grades to identify failing grades
  - Validation Algorithm: Ensures all required fields are filled and grades are within valid ranges
- **File Upload System**: Secure handling of PDF, image, and document files
- **Error Handling**: Comprehensive error management and user feedback
- **Responsive Design**: Mobile-friendly interface

## Technology Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with Font Awesome icons
- **Data Storage**: In-memory (for demo purposes)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd isqueue-dost-system
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and navigate to `http://localhost:5000`

## Usage

### Student Workflow:
1. Register as a student or login if you already have an account
2. Fill out the student information form with SR code, program, campus, etc.
3. Add subjects and their corresponding grades (1-5 scale)
4. Upload required documents (PDF, images, DOC files)
5. Submit for screening
6. Monitor your position in the queue and processing status

### Admin Workflow:
1. Register as an administrator or login
2. View dashboard statistics
3. Process applications in the stipend and appeal queues
4. Download and review uploaded documents
5. Validate documents and process applications

## Campuses Supported

- Pablo Borbon Campus
- Alangilan Campus
- ARASOF Nasugbu Campus
- Lipa Campus
- Malvar Campus
- Rosario Campus
- San Juan Campus
- Balayan Campus
- Lobo Campus
- Lemery Campus
- Aboitiz LIMA Campus

## Academic Programs

### Undergraduate Programs:
- BSChE, BSFE, BSCerE, BSMetE, BSCE, BSSE, BSGE, BSGeoE, BSTE, BSEE, BSCpE, BSECE, BSICE, BSMexE, BSAeE, BSBioE, BSIE, BSME, BSPetE, BSAE, BSNAME

### Graduate Programs:
- PhDECE, PhDEEd, PhDEM, MSAI, MSAM, MSCpE, MSCM, MSEaE, MSECE, MSEM, MSEgyE, MSMSE, MSTE, MEnggCE, MEnggChE, MEnggCpE, MEnggEE, MEnggECE, MEnggEnE, MEnggIE, MEnggME, SMDECE, SBMECE

## Data Structures & Algorithms

### Dictionary Usage:
- Stores student information with key-value pairs
- Enables fast lookups and data organization
- Used for student data storage and retrieval

### List Implementation:
- Manages dynamic arrays of subjects and grades
- Supports iteration and validation operations
- Facilitates grade analysis and processing

### Queue System:
- Two separate queues: Stipend Release and Appeal
- FIFO (First In, First Out) processing
- Position tracking for students
- Thread-safe operations for concurrent access

### Linear Search Algorithm:
- Scans through subject lists to identify failing grades
- Simple and effective for small to medium datasets
- Provides detailed step-by-step processing visualization

### Validation Algorithm:
- Custom rule-based checking system
- Ensures data integrity and completeness
- Validates SR code format, required fields, and grade ranges

## File Structure

```
isqueue-dost-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── student_dashboard.html
│   └── admin_dashboard.html
├── static/               # Static assets
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── uploads/              # Uploaded files directory (created automatically)
```

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- Secure file uploads with extension validation
- CSRF protection
- Input validation and sanitization

## Future Enhancements

- Database integration (PostgreSQL/MySQL)
- Email notifications
- Advanced analytics and reporting
- API endpoints for mobile app integration
- Batch processing capabilities
- Advanced search and filtering

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support or questions, please contact the development team or create an issue in the repository.
