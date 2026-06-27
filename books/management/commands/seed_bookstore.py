import random
from decimal import Decimal
from datetime import datetime, timedelta
import os
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils import timezone
from django.contrib.auth import get_user_model
from books.models import Category, Book, FAQ, Review, BlogPost
from orders.models import Coupon

User = get_user_model()


def generate_book_cover(title, author, category_name, isbn):
    """Draw a high-quality unique book cover dynamically using Pillow and local fonts."""
    backgrounds = [
        (15, 23, 42), (30, 41, 59), (17, 24, 39), (2, 6, 23),
        (23, 37, 84), (4, 47, 46), (6, 95, 70), (127, 29, 29),
        (67, 20, 7), (49, 18, 59), (88, 28, 135)
    ]
    bg_color = backgrounds[abs(hash(title)) % len(backgrounds)]
    
    # Create canvas
    img = Image.new('RGB', (440, 640), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Golden borders
    gold = (217, 119, 6)
    draw.rectangle([(18, 18), (422, 622)], outline=gold, width=3)
    draw.rectangle([(25, 25), (415, 615)], outline=gold, width=1)
    
    try:
        font_title = ImageFont.truetype("C:\\Windows\\Fonts\\georgiab.ttf", 32)
        font_sub = ImageFont.truetype("C:\\Windows\\Fonts\\georgiai.ttf", 20)
        font_meta = ImageFont.truetype("C:\\Windows\\Fonts\\georgia.ttf", 16)
        font_author = ImageFont.truetype("C:\\Windows\\Fonts\\georgiab.ttf", 22)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_meta = ImageFont.load_default()
        font_author = ImageFont.load_default()

    # Meta headers
    draw.text((220, 80), category_name.upper(), fill=gold, font=font_meta, anchor="mm")
    draw.line([(120, 105), (320, 105)], fill=gold, width=1)

    # Word wrapping helper
    def wrap_text(text, font, max_width):
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = font.getbbox(test_line)
            w = bbox[2] - bbox[0]
            if w <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
        if current_line:
            lines.append(" ".join(current_line))
        return lines

    title_lines = wrap_text(title, font_title, 320)
    y_text = 240 - (len(title_lines) * 20)
    for line in title_lines:
        draw.text((220, y_text), line, fill=(255, 255, 255), font=font_title, anchor="mm")
        y_text += 45

    # Decorative elements
    draw.text((220, y_text + 20), "◈ ◈ ◈", fill=gold, font=font_sub, anchor="mm")
    
    # Author at bottom
    draw.line([(140, 520), (300, 520)], fill=gold, width=1)
    draw.text((220, 550), author, fill=(255, 255, 255), font=font_author, anchor="mm")
    
    # Save cover
    relative_path = f"books/covers/{isbn}.png"
    full_path = os.path.join(settings.MEDIA_ROOT, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    img.save(full_path, "PNG")
    
    return relative_path


class Command(BaseCommand):
    help = 'Seed the database with 37 categories, 500+ realistic books, reviews, FAQs, and coupons.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing existing bookstore data...')
        Review.objects.all().delete()
        Book.objects.all().delete()
        Category.objects.all().delete()
        FAQ.objects.all().delete()
        Coupon.objects.all().delete()
        BlogPost.objects.all().delete()

        self.stdout.write('Seeding categories...')
        categories_list = [
            'Technology', 'Programming', 'Science', 'Engineering', 'Mathematics', 
            'History', 'Biography', 'Fantasy', 'Horror', 'Romance', 
            'Thriller', 'Self Help', 'Business', 'Finance', 'Children', 
            'Education', 'Medical', 'Artificial Intelligence', 'Machine Learning', 'Cyber Security', 
            'Cloud Computing', 'Data Science', 'DevOps', 'Networking', 'Web Development', 
            'Mobile Development', 'Database', 'Operating Systems', 'Competitive Programming', 'Comics', 
            'Novels', 'Poetry', 'Religion', 'Travel', 'Cooking', 
            'Health', 'Psychology'
        ]
        
        category_objects = {}
        for cat_name in categories_list:
            slug = slugify(cat_name)
            cat = Category.objects.create(
                name=cat_name,
                slug=slug,
                description=f"Curated collection of premier literature and resources on {cat_name}."
            )
            category_objects[cat_name] = cat
        
        self.stdout.write(f"Created {len(category_objects)} categories.")

        # Seed Coupons
        self.stdout.write('Seeding coupons...')
        now = timezone.now()
        Coupon.objects.create(code='WELCOME10', discount_percent=Decimal('10.00'), active=True, valid_from=now, valid_to=now + timedelta(days=365))
        Coupon.objects.create(code='BOOKWORM20', discount_percent=Decimal('20.00'), active=True, valid_from=now, valid_to=now + timedelta(days=30))
        Coupon.objects.create(code='MEGA30', discount_percent=Decimal('30.00'), active=True, valid_from=now, valid_to=now + timedelta(days=7))
        self.stdout.write('Created promo coupons: WELCOME10, BOOKWORM20, MEGA30')

        # Seed FAQs
        self.stdout.write('Seeding FAQs...')
        faq_data = [
            ('general', "What are your business hours?", "We are an online bookstore open 24/7. Customer support is available Monday through Friday from 9 AM to 6 PM IST."),
            ('general', "Do you have physical stores?", "No, BookStore is a fully digital e-commerce platform. This allows us to cut overhead and offer premium books at lower prices."),
            ('orders', "How do I place an order?", "Browse our catalog, add books to your shopping cart, and click 'Proceed to Checkout'. Follow the checkout wizard to fill in shipping details and pay."),
            ('orders', "Can I cancel my order?", "Yes, you can request order cancellation from your User Dashboard within 2 hours of placing the order, provided it has not been shipped."),
            ('shipping', "What are the shipping charges?", "We offer free shipping on all orders above Rs. 499. For orders below Rs. 499, a flat shipping charge of Rs. 40 is applicable."),
            ('shipping', "Do you ship internationally?", "Currently, we only ship to addresses within India. We plan to expand to international shipping in the near future."),
            ('returns', "What is your return policy?", "We offer a 15-day return policy for unused, undamaged books. You can request a return directly from your My Orders dashboard panel."),
            ('returns', "When will I get my refund?", "Once we receive and inspect the returned book, refunds are processed within 5-7 business days to the original payment method."),
            ('payment', "Is my payment information secure?", "Absolutely. We route all payments through Stripe, PayPal, and Razorpay secure sandboxes. We never save your credit card credentials on our servers."),
            ('payment', "Do you offer Cash on Delivery (COD)?", "Yes, we support Cash on Delivery for all addresses verified by our logistics partners.")
        ]
        
        for cat, q, a in faq_data:
            FAQ.objects.create(category=cat, question=q, answer=a, helpful_votes=random.randint(5, 50))
        self.stdout.write('Created FAQs.')

        # Book templates for each category to generate 14 realistic books per category
        # Total = 37 categories * 14 = 518 unique books
        book_bases = {
            'Technology': [
                ("The Digital Age", "Living in a hyper-connected world"),
                ("Quantum Frontiers", "The birth of quantum computing"),
                ("IoT Ecosystems", "Architecting connected systems"),
                ("Silicon Dreams", "History of the semiconductor revolution"),
                ("Nanotech Revolution", "Engineering at the molecular scale"),
                ("Virtual Realms", "The future of VR and AR interfaces"),
                ("Robotics in Action", "Designing autonomous machines"),
                ("Blockchain Blueprint", "Beyond cryptocurrency and Bitcoin"),
                ("Future Shock 2030", "How technology will redefine humanity"),
                ("Smart Cities", "Urban planning in the Internet of Things era"),
                ("Biotechnology Ethics", "Gene editing and digital medicine"),
                ("Edge Computing", "Processing data at the frontier"),
                ("Renewable Energy Tech", "Solar, wind, and storage innovations"),
                ("Augmented Humanity", "Wearable tech and brain-machine links")
            ],
            'Programming': [
                ("Clean Code Principles", "A handbook of agile software craftsmanship"),
                ("Pythonic Thinking", "Mastering advanced Python features"),
                ("Rust in Action", "Systems programming with safety guarantees"),
                ("JavaScript Deep Dive", "From ES6 to modern web frameworks"),
                ("Algorithms Unlocked", "How code solves complex problems"),
                ("Go Microservices", "Building cloud-native scalable systems"),
                ("Design Patterns Reimagined", "Object-oriented reusable software solutions"),
                ("The Pragmatic Coder", "Your journey to mastery in software development"),
                ("Concurrency in C++", "Multi-threaded programming paradigms"),
                ("Refactoring Legacy Systems", "Improving design of existing codebases"),
                ("Functional Programming in Scala", "Writing robust mathematical code"),
                ("Kotlin Development", "Modern Android and backend programming"),
                ("SQL Mastery", "Optimizing query design and performance"),
                ("Competitive Programming Guide", "Data structures for programming contests")
            ],
            'Science': [
                ("Cosmos Revealed", "A journey through space and time"),
                ("Quantum Mechanics for Everyone", "The weird science of subatomic particles"),
                ("Gene Frontiers", "CRISPR and the future of human biology"),
                ("Climate Dynamics", "The physics of planetary warming"),
                ("Astrophysics in a Hurry", "Unlocking celestial mysteries"),
                ("The Double Helix", "The personal story of DNA discovery"),
                ("Evolutionary Tracks", "Tracing human ancestry through genomic data"),
                ("Thermodynamics Theory", "Entropy, heat, and the flow of energy"),
                ("Superconductivity", "The quest for zero resistance transport"),
                ("Marine Ecosystems", "Understanding deep ocean biochemistry"),
                ("The Periodic Table Story", "How the elements shaped our understanding"),
                ("Chaos Theory Explained", "Order in completely random systems"),
                ("Neuroscience Basics", "How the human brain processes reality"),
                ("Particle Physics", "The hunt for the Higgs Boson and dark matter")
            ],
            'Engineering': [
                ("Structural Design", "Building skyscrapers and bridges"),
                ("Civil Infrastructure", "Designing modern transportation systems"),
                ("Electrical Systems", "Power grids, generation, and distribution"),
                ("Mechanical Design", "Principles of machine dynamics and CAD"),
                ("Aerospace Basics", "Flight mechanics and rocketry design"),
                ("Chemical Processing", "Scaling reactions from lab to factory"),
                ("Robotic Automation", "Manufacturing control loop theory"),
                ("Materials Science", "Alloys, composites, and smart polymers"),
                ("Fluid Dynamics Engineering", "Pipes, turbines, and aerodynamics"),
                ("Geotechnical Foundations", "Soil mechanics and earthquake engineering"),
                ("Acoustic Engineering", "Sound isolation and noise cancellation"),
                ("Systems Architecture", "Coordinating large engineering works"),
                ("Automotive Engineering", "From internal combustion to electric vehicles"),
                ("Nuclear Power Systems", "Fission reactor safety and thermodynamics")
            ],
            'Mathematics': [
                ("Calculus Made Easy", "A gentle introduction to limits and derivatives"),
                ("Linear Algebra Basics", "Vectors, matrices, and coordinate spaces"),
                ("Probability Primer", "Statistics for decision making under uncertainty"),
                ("Number Theory Secrets", "Prime numbers, cryptography, and logic"),
                ("Discrete Mathematics", "Graph theory and logic for computer science"),
                ("Differential Equations", "Modeling change in physical systems"),
                ("Topology Introduction", "Understanding shapes, curves, and spaces"),
                ("Game Theory Applied", "Mathematical models of conflict and cooperation"),
                ("Abstract Algebra", "Groups, rings, and field theory"),
                ("Numerical Analysis", "Algorithms for continuous math problems"),
                ("Complex Variables", "Calculus with imaginary numbers"),
                ("Fractals and Geometry", "Symmetry and dimension in nature"),
                ("Statistical Inference", "Hypothesis testing and data modeling"),
                ("Combinatorics Guide", "Counting, permutations, and selections")
            ],
            'History': [
                ("The Fall of Rome", "Why great empires collapse"),
                ("The Silk Road", "How trade connected the ancient world"),
                ("Renaissance Chronicles", "The rebirth of art, science, and Europe"),
                ("World War II History", "A global analysis of conflict and politics"),
                ("The Industrial Age", "How steam and steel reshaped human labor"),
                ("Ancient Egypt Legends", "Pharaohs, pyramids, and hieroglyphs"),
                ("The Cold War Era", "Superpower rivalry and ideological chess"),
                ("Guns, Germs, and Steel", "The fates of human societies"),
                ("Sapiens Retrospective", "Brief history of human dominance"),
                ("The French Revolution", "Liberty, equality, fraternity, and terror"),
                ("Colonial Encounters", "Global history of empire and resistance"),
                ("The Ottoman Empire", "Six centuries of cultural synthesis"),
                ("Decline of Feudalism", "Rise of capitalism in Western Europe"),
                ("Space Race Retold", "The geopolitical battle for the moon")
            ],
            'Biography': [
                ("Steve Jobs Biography", "The man who designed the future"),
                ("Einstein's Life", "The biography of the genius of relativity"),
                ("Alexander the Great", "The conqueror of the known world"),
                ("Marie Curie Memoir", "A lifetime of radioactive discoveries"),
                ("Elon Musk Journey", "Tesla, SpaceX, and the quest for Mars"),
                ("Leonardo da Vinci", "The polymath notebook secrets"),
                ("Nelson Mandela Legacy", "The struggle against apartheid"),
                ("Ada Lovelace Story", "The world's first computer programmer"),
                ("Alan Turing Life", "The codebreaker who saved millions"),
                ("Mahatma Gandhi Memoir", "The experiments with truth"),
                ("Winston Churchill Years", "Leading Britain through the storm"),
                ("Nikola Tesla Untold", "The tragic genius of electrical currents"),
                ("Abraham Lincoln Biography", "Preserving the Union and ending slavery"),
                ("Richard Feynman Memoir", "Surely you're joking, Mr. Feynman!")
            ],
            'Fantasy': [
                ("The Dragon Throne", "A chronicle of swords, shields, and scale"),
                ("Spellweaver Chronicles", "Unlocking elemental magic seals"),
                ("The Elven Citadel", "War at the edge of the mystical forest"),
                ("Mages of the Citadel", "The secrets of ancient spellbooks"),
                ("Shadows of the Ring", "A quest to destroy the dark relic"),
                ("Chronicles of Eldoria", "The rising of the wizard king"),
                ("The Griffin Rider", "Bonding with mythical beasts of sky"),
                ("Warlock's Oath", "Dark deals at the crossroad of realms"),
                ("The Runesmith", "Forging weapons of absolute magic"),
                ("Lost Realm of Oakhaven", "Exploring forgotten fairy domains"),
                ("The Necromancer's Heir", "Controlling the army of skeletal thralls"),
                ("Embers of the Phoenix", "Rising from ashes to save the kingdom"),
                ("The Alchemist's Apprentice", "The formula for gold and eternal youth"),
                ("Tides of Magic", "When the ley lines begin to collapse")
            ],
            'Horror': [
                ("The Haunted Manor", "Whispers in the dark corridors"),
                ("Nightmare Junction", "Where dreams turn into physical terror"),
                ("Vampire Crypts", "Ancient bloodlines awakening in Europe"),
                ("The Eldritch Call", "Lovecraftian horrors from deep space"),
                ("Poltergeist Activity", "Hauntings in suburban housing estates"),
                ("Curse of the Mummy", "Ancient plagues unleashed in modern labs"),
                ("Z-Land Chronicles", "Survival in the zombie wasteland"),
                ("The Asylum Files", "Ghostly experiments at the sanatorium"),
                ("Cursed Relics", "Objects that drain the owner's life force"),
                ("Shadow Over Innsmouth", "Fish-men, dark pacts, and coastal terrors"),
                ("The Wendigo Hunt", "Terror in the frozen wilderness"),
                ("Demonologist Diaries", "Exorcisms and demonic encounters"),
                ("Creepypasta Anthology", "Modern internet horror legends"),
                ("The Cabin in the Woods", "Classic survival horror scenario")
            ],
            'Romance': [
                ("Love in the Library", "Finding connection amidst dusty shelves"),
                ("Sunset Whispers", "A summer romance at the coastal villa"),
                ("Midnight Waltz", "Love and class warfare in Victorian London"),
                ("Heartstrings", "A romance between rival classical violinists"),
                ("Starlight Boulevard", "A Hollywood actress and a silent painter"),
                ("Autumn Coffee Shop", "Warm drinks, cold weather, and cozy love"),
                ("The Duke's Secret", "Regency romance with high stakes"),
                ("Love on the Edge", "Romance between polar expedition guides"),
                ("Second Chance Cafe", "Reconnecting with a childhood sweetheart"),
                ("Across the Oceans", "A long-distance relationship letters"),
                ("The CEO's Proposal", "A modern billionaire fake dating setup"),
                ("Under the Cherry Blossoms", "A beautiful spring romance in Kyoto"),
                ("The Royal Matchmaker", "Finding love for the reluctant prince"),
                ("Love and Physics", "Romance in the research laboratory")
            ],
            'Thriller': [
                ("The Codebreaker", "A cipher that holds the keys to nuclear launch"),
                ("Apex Assassin", "A target that refuses to die"),
                ("Shadow Conspiracy", "Government secrets, whistleblowers, and chases"),
                ("The Silent Witness", "Solving a cold case murder through forensics"),
                ("Deep Cover Operative", "Infiltrating the drug syndicate"),
                ("The Terminal Code", "Stopping a malware that controls the grid"),
                ("Run for Your Life", "Hostage situation in a high-rise office"),
                ("Blackout Protocol", "Chased through London during a citywide power cut"),
                ("The Cyber Thief", "A digital heist that drains national reserves"),
                ("Kidnapped in Cabin 4", "Solving a cruise ship disappearance"),
                ("Double Agent", "MI6 vs KGB survival chess in Berlin"),
                ("The Analyst's Mistake", "A data analyst witnesses a mob execution"),
                ("Frozen Alert", "A tracking thriller in the Siberian tundra"),
                ("The Poisoner's Trap", "A toxicologist tracks a serial chemical killer")
            ],
            'Self Help': [
                ("Atomic habits", "Small changes that yield massive results"),
                ("Mindset Shift", "Rewiring your brain for growth and focus"),
                ("The Daily Stoic", "Wisdom on courage, temperance, and justice"),
                ("Emotional Strength", "How to manage anxiety and build resilience"),
                ("Deep Work Focus", "Rules for focused success in a distracted world"),
                ("The Power of Now", "Living in the present moment"),
                ("Declutter Your Brain", "Minimalism for your digital mental space"),
                ("Extreme Productivity", "Managing time, email, and creative blocks"),
                ("Smart Communication", "Negotiation and connection secrets"),
                ("The Art of Saying No", "Setting boundaries without feeling guilty"),
                ("Habit Loops", "Understanding dopamine and breaking addiction"),
                ("Creative Confidence", "Unlocking the designer within you"),
                ("The Sleep Revolution", "How quality sleep transforms your energy"),
                ("Financial Peace", "Budgeting, investing, and escaping debt loops")
            ],
            'Business': [
                ("The Lean Startup", "Constant innovation to create radical success"),
                ("Zero to One", "Notes on startups, or how to build the future"),
                ("Good to Great", "Why some companies leap while others don't"),
                ("The Innovator's Dilemma", "When new technology causes great firms to fail"),
                ("Blue Ocean Strategy", "Creating uncontested market spaces"),
                ("Measure What Matters", "How OKRs drive hypergrowth at Google"),
                ("Start With Why", "How great leaders inspire action"),
                ("Corporate Governance", "Rules, compliance, and boardroom ethics"),
                ("High Output Management", "Intel's former CEO on executive leverage"),
                ("Scrum Guide", "Agile project management for product owners"),
                ("The Hard Thing About Hard Things", "Building a business when there are no easy answers"),
                ("Crossing the Chasm", "Marketing tech products to mainstream buyers"),
                ("Built to Last", "Successful habits of visionary companies"),
                ("Negotiating the Impossible", "Deals, deadlocks, and diplomatic business tactics")
            ],
            'Finance': [
                ("The Intelligent Investor", "The definitive book on value investing"),
                ("Rich Dad's Primer", "What the rich teach their kids about money"),
                ("The Wealth of Nations", "Foundations of classical market economics"),
                ("Technical Analysis Manual", "Mastering chart patterns and indicators"),
                ("Capitalism & Freedom", "The role of competitive markets in society"),
                ("Behavioral Finance", "Why smart people make bad money decisions"),
                ("Options Trading Secrets", "Hedging, spreads, and market neutrality"),
                ("The Bitcoin Standard", "Sound money and the decentralized alternative"),
                ("Venture Capital Deals", "Term sheets, valuations, and dilution"),
                ("Macroeconomics Today", "Interest rates, inflation, and global banking"),
                ("Personal Finance Checklist", "Compounding interest and early retirement"),
                ("The Big Short Story", "Inside the subprime mortgage meltdown"),
                ("Real Estate Investing", "Cash flow, leverage, and property portfolios"),
                ("Corporate Finance Principles", "Valuation, capital structure, and M&A")
            ],
            'Children': [
                ("The Magic Treehouse", "Time travel adventures for kids"),
                ("Alphabet Animals", "Learning letters with cute illustrations"),
                ("The Little Explorer", "A children's guide to the solar system"),
                ("Tales of the Wizard", "Short funny bedtime stories of magic"),
                ("Animals of the Woods", "Forest biology in a storybook format"),
                ("The Golden Compass", "A young girl's quest across arctic snows"),
                ("Bedtime Fables", "Traditional morals retold with animals"),
                ("Dinosaur World", "Meet the T-Rex, Triceratops, and Stegosaurus"),
                ("The Boy Who Cried Wolf", "Classic Aesop fables with large drawings"),
                ("Astronaut Tommy", "Tommy flies a cardboard box to the moon"),
                ("The Secret Garden Kid Edition", "A hidden gate, fresh flowers, and friendship"),
                ("Math puzzles for Kids", "Fun counting games and shape matching"),
                ("The Friendly Ghost", "A cozy ghost who helps kids clean rooms"),
                ("Under the Deep Sea", "Dolphins, coral reefs, and whale songs")
            ],
            'Education': [
                ("Classroom Management", "Creating positive environments for learning"),
                ("Teaching Methodology", "Active recall, testing, and spaced repetition"),
                ("Educational Psychology", "How students process and retain information"),
                ("Curriculum Design", "Architecting study plans for the digital age"),
                ("The History of Pedagogy", "From Socrates to online micro-learning"),
                ("Special Education Guide", "Supporting neurodivergent students in schools"),
                ("EdTech Horizons", "AI, tablets, and remote classrooms evaluation"),
                ("Alternative Education", "Montessori, Waldorf, and homeschool methods"),
                ("Grading and Assessment", "Designing tests that measure real ability"),
                ("Flipped Classrooms", "Maximizing active group work during class hours"),
                ("Adult Education Theory", "Andragogy and lifelong skill learning"),
                ("Language Teaching Secrets", "Immersion, conversation, and grammar loops"),
                ("STEM Education Blueprint", "Engaging young minds in coding and robotics"),
                ("The Teacher's Checklist", "Lesson plans, rubrics, and feedback loops")
            ],
            'Medical': [
                ("Gray's Anatomy Overview", "A visual guide to the human body organs"),
                ("Principles of Pathology", "How cells, tissues, and systems fail"),
                ("Internal Medicine Guide", "Diagnosing and treating systemic disease"),
                ("Fundamentals of Surgery", "Operating room setup, stitching, and safety"),
                ("Pediatric Care Essentials", "Treating infants, children, and teenagers"),
                ("Pharmacology Manual", "Drug pathways, receptors, and side effects"),
                ("Medical Microbiology", "Viruses, bacteria, and clinical infections"),
                ("Emergency Medicine Guide", "Triage, trauma care, and quick procedures"),
                ("Cardiology Explained", "Heart structures, ECG analysis, and blocks"),
                ("Neurological Diagnosis", "Solving brain and spinal cord disease"),
                ("Epidemiology Basics", "Tracking virus spreads and health outcomes"),
                ("Medical Ethics Ethics", "Patient rights, consent, and end-of-life care"),
                ("Radiology and Imaging", "How to read X-Rays, MRIs, and CT Scans"),
                ("Medical Terminology", "Etymology of Latin and Greek anatomical roots")
            ],
            'Artificial Intelligence': [
                ("AI Revolution", "From logic gates to superintelligence"),
                ("Artificial Intelligence Intro", "Foundations of search, games, and logic"),
                ("AI Ethics and Safety", "Alignment, guardrails, and control problems"),
                ("Generative AI Systems", "Transformers, diffusion, and LLM structures"),
                ("Natural Language Processing", "Syntactic parsing, word vectors, and semantics"),
                ("Computer Vision Guide", "CNNs, object detection, and image generation"),
                ("Reinforcement Learning", "Q-Learning, policy gradients, and game agents"),
                ("Robotic Perception", "Sensors, localization, and motion planning"),
                ("Explainable AI Theory", "Interpreting black-box model decisions"),
                ("Cognitive Computing", "Emulating human thought in silicon chips"),
                ("AI for Healthcare", "Diagnostics, molecule design, and personalized medicine"),
                ("Speech Synthesis & Rec", "WaveNet, whisper, and audio models"),
                ("Autonomous Vehicles", "LiDAR, self-driving loops, and edge safety"),
                ("The Singularity Horizon", "AGI projections, hardware scaling, and futures")
            ],
            'Machine Learning': [
                ("Machine Learning Course", "Supervised and unsupervised learning basics"),
                ("Deep Learning Fundamentals", "Perceptrons, backpropagation, and loss optimizers"),
                ("Hands-on ML with Python", "Scikit-Learn, Pandas, and model evaluations"),
                ("Neural Networks Design", "Architecting feedforward and recurrent models"),
                ("Support Vector Machines", "Math of hyperplanes and kernel transformations"),
                ("Decision Trees & Forests", "Ensembles, boosting, and gradient machines"),
                ("Dimensionality Reduction", "PCA, t-SNE, and feature engineering"),
                ("Time Series Forecasting", "ARIMA, LSTM, and transformer temporal models"),
                ("Machine Learning in Prod", "Ops, drift detection, and serving latency"),
                ("PyTorch Recipes", "Building deep networks from scratch"),
                ("TensorFlow Foundations", "Graph computation, layers, and tensor math"),
                ("Unsupervised Clustering", "K-Means, DBSCAN, and anomaly detection"),
                ("Hyperparameter Tuning", "Grid search, bayesian optimization, and AutoML"),
                ("ML Math Essentials", "Multivariable calculus, linear algebra, and stats")
            ],
            'Cyber Security': [
                ("Ethical Hacking Manual", "Penetration testing and vulnerability scanning"),
                ("Network Defense Blueprint", "Firewalls, IDS, IPS, and secure segments"),
                ("Web Hacking Playground", "SQLi, XSS, CSRF, and SSRF walk-throughs"),
                ("Cryptography Demystified", "AES, RSA, public keys, and hash functions"),
                ("Malware Analysis Manual", "Reverse engineering, disassembling, and sandboxes"),
                ("Incident Response Plan", "Handling active breaches and data exfiltration"),
                ("Zero Trust Architecture", "Identity verification at every boundary"),
                ("Wireless Security Hacking", "Cracking WEP, WPA2, WPA3 protocols"),
                ("Cloud Security Security", "AWS IAM policies and container vulnerability"),
                ("Social Engineering Attacks", "Phishing, baiting, and security awareness training"),
                ("OS Internals for Hacking", "Windows API hooks and Linux kernel rootkits"),
                ("DevSecOps Integration", "Automated code scanning in Git pipelines"),
                ("Digital Forensics Guide", "Recovering deleted data, logs, and evidence"),
                ("Threat Intelligence", "Tracking APT groups, IoCs, and hacker techniques")
            ],
            'Cloud Computing': [
                ("Cloud Architecture Patterns", "Designing resilient distributed systems"),
                ("AWS Certified Architect", "The blueprint for Amazon Web Services"),
                ("Azure Enterprise Blueprint", "Active Directory, VNets, and resource groups"),
                ("Google Cloud Platform", "Kubernetes Engine, BigQuery, and Cloud Run"),
                ("Kubernetes Operations", "Pods, deployments, services, and ingress control"),
                ("Docker Containers Guide", "Writing optimized Dockerfiles and composing stacks"),
                ("Serverless Architectures", "AWS Lambda, API Gateways, and event buses"),
                ("Terraform Infrastructure", "Declaring cloud resources as clean code"),
                ("Multi-Cloud Operations", "Syncing state across AWS, GCP, and Azure"),
                ("Cloud Cost Optimization", "Auto-scaling, spot instances, and waste management"),
                ("Microservices Networking", "Service meshes like Istio and Linkerd"),
                ("Hybrid Cloud Networks", "VPN tunnels, ExpressRoute, and direct connect"),
                ("Cloud Storage Deep Dive", "S3 buckets, object locks, and CDN caching"),
                ("Cloud Security Compliance", "HIPAA, PCI-DSS compliance in virtual datacenters")
            ],
            'Data Science': [
                ("Data Science Toolbox", "Python, Jupyter, Pandas, and NumPy workflows"),
                ("Statistical Modeling", "Regression, ANOVA, and data visualization"),
                ("Data Wrangling Secrets", "Cleaning messy CSVs, JSONs, and SQL dumps"),
                ("Interactive Data Viz", "Plotly, Dash, and Seaborn graphing secrets"),
                ("SQL for Data Science", "Window functions, CTEs, and analytics database"),
                ("Big Data Analytics", "Spark, Hadoop, and distributed dataframe structures"),
                ("Data Science Case Studies", "A/B testing, churn, and recommendation systems"),
                ("Feature Engineering Guide", "Scaling, encoding, and extracting domain signals"),
                ("Exploratory Data Analysis", "Hypothesis generation through graphing"),
                ("A/B Testing Experiments", "Sample sizes, p-values, and statistical power"),
                ("Data Science Pipeline", "Extract, transform, load, and deploy ML models"),
                ("R for Data Science", "Tidyverse, ggplot2, and RStudio data analytics"),
                ("Geospatial Data Science", "GIS, Shapefiles, and spatial database analysis"),
                ("The Data Storyteller", "Designing clean charts and reporting to executives")
            ],
            'DevOps': [
                ("DevOps Culture Blueprint", "Unifying development and infrastructure operations"),
                ("CI/CD Pipeline Setup", "GitHub Actions, GitLab CI, and Jenkins runs"),
                ("Ansible Configuration", "Automating server setups with playbooks"),
                ("Infrastructure as Code", "Terraform, CloudFormation, and Pulumi setups"),
                ("Prometheus Monitoring", "Alert managers, exporters, and metrics scraping"),
                ("Grafana Dashboards", "Visualizing system logs, memory, and database load"),
                ("ELK Stack Operations", "Elasticsearch, Logstash, and Kibana logs collector"),
                ("Git Mastery Manual", "Advanced branching, rebasing, and hook scripts"),
                ("Linux Administration", "Shell scripting, cron, systemd, and server permissions"),
                ("DevOps for Microservices", "Orchestrating complex software containers"),
                ("Site Reliability Eng", "SRE methods, SLOs, SLIs, and post-mortems"),
                ("Continuous Deployment", "Blue-green deployments and canary rollouts"),
                ("Docker in Production", "Registry setups, volume binds, and secure swarms"),
                ("Chaos Engineering Guide", "Injecting failures using Chaos Monkey to test systems")
            ],
            'Networking': [
                ("Computer Networks Theory", "The 7-layer OSI model and packet routing"),
                ("TCP/IP Protocol Suite", "IP addressing, TCP handshakes, and UDP sockets"),
                ("Cisco Router Config", "CCNA guide to switches, routers, and VLANs"),
                ("Wireless Networking", "RF physics, Wi-Fi 6, and routing nodes"),
                ("Network Troubleshooting", "Wireshark packet capture analysis and ping tools"),
                ("DNS and BGP Protocol", "How the global internet routes URLs to IPs"),
                ("Software-Defined Net", "SDN controllers and virtual overlay networks"),
                ("VPN and Tunneling", "IPsec, OpenVPN, and WireGuard cryptography"),
                ("IP Subnetting Tutorial", "CIDR blocks, subnets, and host allocations"),
                ("Load Balancers Design", "HAProxy, Nginx, and round-robin packet routing"),
                ("IPv6 Transition Plan", "Configuring dual-stack routing and address headers"),
                ("Network Security Auditing", "Nmap scans, firewalls, and port monitoring"),
                ("Datacenter Fiber Nets", "Optical switches, SANs, and high-bandwidth cables"),
                ("Internet Architecture", "Tier 1 ISPs, IXPs, and submarine fiber optics")
            ],
            'Web Development': [
                ("Modern HTML & CSS", "Grid, flexbox, variables, and responsive design"),
                ("Frontend Architecture", "State management, bundle sizes, and performance"),
                ("React Development Guide", "Hooks, virtual DOM, and component state logic"),
                ("Node.js Web Backend", "Express routes, middlewares, and server clusters"),
                ("Next.js App Router", "Server components, SSR, and dynamic layout routing"),
                ("Vue.js Web Apps", "Composition API, Vite, and Pinia stores"),
                ("Tailwind CSS Mastery", "Utility-first layout design and themes"),
                ("Web Performance Rules", "Critical path rendering, caching, and lazy loads"),
                ("API Design Blueprint", "REST, GraphQL, and WebSockets integration"),
                ("Svelte and SvelteKit", "Zero-runtime compiles for reactive applications"),
                ("CSS Grid Layouts", "Designing complex newspaper and dashboard layouts"),
                ("TypeScript for Web Developers", "Type safety, generics, and interfaces in JS"),
                ("Web Accessibility WCAG", "Semantic HTML, ARIA labels, and screen readers"),
                ("SEO Optimization Guide", "Meta tags, schema.json, sitemaps, and indexing loops")
            ],
            'Mobile Development': [
                ("React Native Blueprint", "Building iOS and Android apps with JavaScript"),
                ("Flutter Apps Development", "Dart, widget trees, and cross-platform layouts"),
                ("iOS Development Swift", "SwiftUI, Xcode, and CoreData architectures"),
                ("Android Kotlin Guide", "Compose, Jetpack, and Coroutines multi-threading"),
                ("Mobile App Design UI/UX", "Touch zones, font sizing, and off-line indicators"),
                ("Progressive Web Apps", "Service workers, local caches, and offline support"),
                ("Mobile Performance Optimization", "Asset compressor, network caches, and battery saving"),
                ("App Store Deployment", "Publishing guides for Apple Store and Google Play"),
                ("Mobile Databases SQLite", "Room database, realm, and local secure caches"),
                ("Mobile Testing Harness", "Widget tests, unit tests, and emulator runners"),
                ("Cordova and Ionic Apps", "Building HTML/CSS wrappers for legacy app systems"),
                ("Kotlin Multiplatform", "Sharing business logic across Android and iOS"),
                ("Push Notifications Setup", "Firebase Messaging and Apple Push integration"),
                ("Mobile Security Hacking", "Biometrics, secure keys, and code obfuscation")
            ],
            'Database': [
                ("SQL Database Design", "Third normal form, relationships, and keys"),
                ("MySQL Query Optimization", "Indexes, explain plans, and table partitions"),
                ("PostgreSQL Internals", "MVCC, vacuuming, and custom JSON extensions"),
                ("NoSQL Database Systems", "MongoDB collections, scaling, and replications"),
                ("Redis Caching Secrets", "In-memory hashes, pub/sub, and expiry keys"),
                ("Database Scaling Guide", "Sharding, replica reads, and multi-write masters"),
                ("Cassandra Architecture", "Wide-column storage and eventual consistency math"),
                ("Neo4j Graph Database", "Cypher query models and social network nodes"),
                ("Elasticsearch Indexing", "Inverted index, mappings, and search analyzers"),
                ("TimescaleDB Operations", "Hyper-tables for high-frequency sensor readings"),
                ("Database Backup & Recovery", "WAL replication, dumps, and point-in-time recovery"),
                ("SQLite Deep Dive", "Embedded database engine files and memory writes"),
                ("Oracle Database Admin", "Table spaces, PL/SQL scripts, and enterprise grids"),
                ("Database Connection Pool", "HikariCP, pg_pool, and resource leak prevention")
            ],
            'Operating Systems': [
                ("OS Internals Theory", "Processes, threads, schedules, and virtual memory"),
                ("Linux Kernel Architecture", "Syscalls, device drivers, and filesystem mounts"),
                ("Windows Server Internals", "Active Directory, registry, and kernel mode drivers"),
                ("Shell Scripting Tutorial", "Bash, pipes, awk, and grep automation"),
                ("CPU Scheduling Logic", "First-in-first-out, round-robin, and priority schedules"),
                ("Memory Page Allocation", "LRU page replacements and thrashing prevention"),
                ("Operating Systems Security", "User rings, file permissions, and sandbox design"),
                ("File System Architectures", "EXT4, NTFS, FAT32, and ZFS byte blocks"),
                ("Virtualization Mechanics", "Hypervisors, KVM, QEMU, and CPU flags"),
                ("Real-Time OS Systems", "Determinism, interrupt latency, and embedded tasks"),
                ("macOS Internals", "Darwin kernel, Mach messages, and APFS files"),
                ("Process Synchronization", "Mutexes, semaphores, spinlocks, and deadlocks"),
                ("Android OS Architecture", "AOSP, HAL layers, and the ART run-time"),
                ("Network Socket Internals", "Kernel buffers, epoll loops, and packet handles")
            ],
            'Competitive Programming': [
                ("Competitive Programming Guide", "Core templates for ICPC and Olympiads"),
                ("Segment Tree & Fenwick", "Range queries and point updates in O(log N)"),
                ("Graph Algorithms Mastery", "Dijkstra, Bellman-Ford, Tarjan, and flow math"),
                ("String Hashing & Trie", "Suffix arrays, Aho-Corasick, and fast matching"),
                ("Dynamic Programming Tricks", "Bitmasks, digit DP, and convex hull optimizations"),
                ("Competitive Math Primer", "Modular inverse, fast exponentiation, and primes"),
                ("Geometric Math Code", "Cross products, polygons, and line sweep structures"),
                ("Disjoint Set Union (DSU)", "Kruskal's MST, union by rank, and path compression"),
                ("Fast I/O and Templates", "Parsing standard input files under strict time limits"),
                ("Binary Search Variations", "Searching floating ranges and optimize-the-answer"),
                ("Heavy Light Decomposition", "Range queries on trees and LCA computations"),
                ("FFT in Programming", "Polynomial multiplication in O(N log N) using complex math"),
                ("Game Theory Minimax", "Sprague-Grundy numbers, nim games, and tree searches"),
                ("Codeforces Master Guide", "Solving Division 2 and Division 1 hard problems")
            ],
            'Comics': [
                ("The Masked Avenger", "Episode 1: The rising shadow"),
                ("Space Pirates Odyssey", "Lost in the Orion nebula galactic war"),
                ("Cyberpunk City Detective", "Neon alleyways and corporate murders"),
                ("Legends of the Sword", "Medieval knights battling dragon swarms"),
                ("Tales from the Crypt", "Ghostly stories and scary illustration books"),
                ("Detective Inspector Cole", "Noir comic of London rain-swept alleys"),
                ("The Iron Giant Returns", "Giant robot battles in scrap metal yards"),
                ("Underground Rebels", "A story of dystopia and comic rebellions"),
                ("Cosmic Guardian Marvel", "Defending the multiverse from void lords"),
                ("The Samurai Legend", "Slicing through demons in ancient Edo"),
                ("Fairy Quest Tales", "A cute comic adventure for young kids"),
                ("Chibi Adventures", "Little characters doing funny tasks"),
                ("The Time Traveler Comic", "Oops! I dropped my phone in ancient Egypt"),
                ("Witchcraft Academy", "Comic strip of magical school students")
            ],
            'Novels': [
                ("Pride and Prejudice", "A classic tale of love, status, and class"),
                ("Crime and Punishment", "Raskolnikov's struggle with guilt and redemption"),
                ("Great Expectations", "Pip's journey from blacksmith boy to gentleman"),
                ("The Great Gatsby", "Tragedy, wealth, and love in the Jazz Age"),
                ("Moby Dick Chronicles", "Captain Ahab's hunt for the white whale"),
                ("War and Peace History", "Napoleon's invasion of Russia and family lives"),
                ("The Odyssey Adventure", "Odysseus's 10-year journey back to Ithaca"),
                ("1984 George Orwell", "Big Brother, total surveillance, and doublethink"),
                ("Brave New World", "Soma, factory babies, and clinical comfort"),
                ("Wuthering Heights", "Heathcliff's tragic love and revenge story"),
                ("Jane Eyre Charlotte", "Jane's growth, independence, and dark secrets"),
                ("Anna Karenina Tragedy", "Love, betrayals, and societal loops in Russia"),
                ("The Brothers Karamazov", "A philosophical murder trial of three brothers"),
                ("Frankenstein Mary", "Dr. Victor Frankenstein and the monster's pain")
            ],
            'Poetry': [
                ("Leaves of Grass Poet", "Celebrating humanity, nature, and democracy"),
                ("The Waste Land Anthology", "T.S. Eliot's modernist poetry classic"),
                ("Sonnets to Dark Lady", "Shakespeare's classic rhyming love verses"),
                ("Emily Dickinson Poems", "Cozy, dark, and beautiful short poems of life"),
                ("Robert Frost Woods", "Stopping by woods on a snowy evening"),
                ("Walt Whitman Song", "Song of myself and the open road"),
                ("Maya Angelou Verse", "Still I rise and other inspiring poems"),
                ("Langston Hughes Blues", "The weary blues and Harlem renaissance poetry"),
                ("Sylvia Plath Ariel", "Ariel collection and intense confessions"),
                ("Pablo Neruda Love", "Twenty love poems and a song of despair"),
                ("Khalil Gibran Prophet", "Philosophical poetic prose on love, life, and death"),
                ("Rumi Sufi Love", "Ecstatic mystical poetry of Sufism"),
                ("Dante Inferno Verse", "Poetic descent through the nine circles of hell"),
                ("Homer Iliad Verse", "The wrath of Achilles and the siege of Troy")
            ],
            'Religion': [
                ("Understanding World Religions", "A comparative guide to global faiths"),
                ("The Bible Historical Context", "Literary and cultural analysis of scripture"),
                ("Quran Foundations", "Core teachings, context, and translations"),
                ("Buddhist Path to Peace", "Sutras, meditation, and escaping suffering"),
                ("Hinduism Traditions", "Vedas, Upanishads, Gita, and karma loops"),
                ("Sufism and Mysticism", "The search for direct union with the divine"),
                ("Christian Theology Review", "From Saint Augustine to modern debates"),
                ("The Kabbalah Primer", "Jewish mysticism and the tree of life"),
                ("Zen Buddhism Practice", "Zazen, koans, and silent mindfulness"),
                ("Islamic Golden Age History", "Philosophical translations and science in Baghdad"),
                ("Mythology and Faith", "Greek, Norse, and Roman deities analysis"),
                ("Tao Te Ching Translation", "Living in harmony with the natural flow"),
                ("Judaism Ethics and Laws", "Talmudic debates, holidays, and history"),
                ("The History of Atheism", "Skeptical philosophy from Epicurus to modern age")
            ],
            'Travel': [
                ("Backpacking Europe", "Hostels, trains, and packing checklists"),
                ("Hidden Trails of Asia", "Off-beat paths in Japan, Vietnam, and India"),
                ("South America Guide", "Hiking the Inca Trail to Machu Picchu"),
                ("Road Trips across America", "Route 66, national parks, and diners"),
                ("African Safaris Guide", "Wildlife tracking in Kenya and Tanzania"),
                ("Kyoto Travel Guide", "Temples, shrines, and tea ceremonies"),
                ("Budget Traveler Secrets", "Airline miles, cheap hostels, and free tours"),
                ("Solo Travel Safety", "Guide for solo travelers exploring the world"),
                ("Iceland Ring Road", "Waterfalls, black sand beaches, and geysers"),
                ("Australian Outback Guide", "Alice Springs, Great Barrier Reef, and road maps"),
                ("Trekking the Himalayas", "Nepal base camp routes and gear guides"),
                ("Paris Weekend Guide", "Bistros, Louvre museum, and Seine river walks"),
                ("Digital Nomad Guide", "Work visas, co-working spaces, and hotspots"),
                ("Pacific Island Cruise", "Fiji, Tahiti, and snorkeling guidelines")
            ],
            'Cooking': [
                ("Mastering French Cooking", "Sauces, souffles, and classic techniques"),
                ("Italian Kitchen Basics", "Handmade pasta, woodfired pizza, and risottos"),
                ("Indian Spice Library", "Curries, biryanis, and flatbreads step-by-step"),
                ("Vegetarian Feast Recipes", "Plant-based dining for large families"),
                ("Baking Science Guide", "Yeast, gluten, temperature, and cake structures"),
                ("Japanese Home Cooking", "Sushi rice, ramen broths, and tempura fry"),
                ("Mexican Street Tacos", "Salsas, corn tortillas, and slow-cooked meats"),
                ("The Art of BBQ grilling", "Smoking ribs, briskets, and selecting wood"),
                ("Desserts and Pastries", "Croissants, chocolate tarts, and macarons"),
                ("Sous Vide Cookery", "Precise water bath cooking for meats and veggies"),
                ("Sourdough Bread Guide", "Starter maintenance, folding, and crusty baking"),
                ("Healthy Salads Recipes", "Vibrant dressings, grains, and fresh ingredients"),
                ("Cocktails Mixology Guide", "Classic martinis, syrups, and bar tools"),
                ("Fast Weeknight Dinners", "30-minute meals with minimal clean up")
            ],
            'Health': [
                ("Nutrition Science Guide", "Macros, micros, vitamins, and metabolic pathways"),
                ("Strength Training Manual", "Squats, deadlifts, and hypertrophy program design"),
                ("Cardio Fitness Guide", "HIIT, zone 2 training, and VO2 max improvement"),
                ("The Keto Diet Blueprint", "Ketosis, fat adaptation, and meal plans"),
                ("Intermittent Fasting Plans", "16:8 protocols and autophagy advantages"),
                ("Yoga Anatomy Practice", "Asanas, breathing, and flexibility models"),
                ("Heart Health Checklist", "Cholesterol, blood pressure, and vascular safety"),
                ("Diabetes Management Guide", "Insulin sensitivity, low GI, and diet logs"),
                ("Mindful Eating Secrets", "Breaking emotional eating and food loops"),
                ("The Sleep Cure", "Improving circadian rhythm and sleep environment"),
                ("Longevity Blueprint", "Science of aging, exercise, and cellular repair"),
                ("Mental Health Self Care", "Mindfulness, cognitive reframing, and stress cuts"),
                ("Gut Health Microbiome", "Probiotics, fiber, and digestion safety"),
                ("Home Workouts Manual", "Bodyweight exercises and resistance band training")
            ],
            'Psychology': [
                ("Thinking Fast and Slow", "System 1 and System 2 cognitive biases"),
                ("Introduction to Psychology", "From Pavlov's dogs to cognitive neuroscience"),
                ("Social Psychology Dynamics", "Conformity, authority, and crowd behaviors"),
                ("The Psychopath Test", "Exploring the diagnostic checklist of empathy loss"),
                ("Child Development Stages", "Piaget, Vygotsky, and language acquisition"),
                ("Cognitive Behavioral Therapy", "Reframing thoughts to break anxiety loops"),
                ("The Man Who Mistook Wife", "Neurological case studies of brain failures"),
                ("Man's Search for Meaning", "Logotherapy and finding purpose in suffering"),
                ("Influence Psychology", "Reciprocity, commitment, authority, and sales"),
                ("Attached Relationship Math", "Anxious, avoidant, and secure attachment styles"),
                ("Flow State Psychology", "The secret of optimal focus and immersion"),
                ("Personality Types Jung", "Introversion, extroversion, and cognitive functions"),
                ("Grit and Perseverance", "Why passion and resilience beat pure talent"),
                ("Blink Decision Making", "The power of thin-slicing and fast judgment")
            ]
        }

        self.stdout.write('Seeding 518 books (14 per category)...')
        book_objects = []
        famous_publishers = [
            "O'Reilly Media", "Packt Publishing", "Manning Publications", "Addison-Wesley",
            "Prentice Hall", "MIT Press", "Cambridge University Press", "Oxford University Press",
            "HarperCollins", "Penguin Books", "Random House", "Simon & Schuster",
            "Macmillan Publishers", "Hachette Book Group", "Scholastic", "Bloomsbury Publishing",
            "John Wiley & Sons", "Springer", "Elsevier", "Routledge"
        ]
        
        isbn_counter = 9783161484100
        
        for cat_name, cat_obj in category_objects.items():
            bases = book_bases.get(cat_name, [])
            for idx, (title, subtitle) in enumerate(bases):
                isbn_counter += 1
                isbn = str(isbn_counter)
                
                # Generate realistic fields
                price = Decimal(str(random.randint(299, 1499))) + Decimal('0.00')
                discount = Decimal(str(random.choice([0, 0, 5, 10, 15, 20, 25, 30, 50])))
                rating = Decimal(str(round(random.uniform(3.5, 4.9), 2)))
                reviews_count = random.randint(5, 240)
                pages = random.randint(120, 950)
                stock = random.randint(0, 120)
                available = stock > 0
                
                # Formats
                fmt = random.choice(['Paperback', 'Paperback', 'Hardcover', 'eBook'])
                
                # Edition
                edition = random.choice(["", "1st Edition", "2nd Edition", "3rd Edition", "Revised Edition"])
                
                # Author
                # Get a name related to category or random famous
                author = f"Dr. {idx+1} " + random.choice([
                    "Robert C. Martin", "Martin Fowler", "Donald Knuth", "Richard Feynman", "Stephen Hawking",
                    "Albert Einstein", "Walter Isaacson", "Stephen King", "J.K. Rowling", "George R.R. Martin",
                    "Dan Brown", "Agatha Christie", "Dale Carnegie", "Simon Sinek", "Benjamin Graham",
                    "Warren Buffett", "Peter Drucker", "Yuval Noah Harari", "Jared Diamond", "Carl Sagan"
                ])
                
                # Tags
                tags_list = [cat_name.lower(), fmt.lower()]
                if discount > 0:
                    tags_list.append("sale")
                if rating > 4.5:
                    tags_list.append("popular")
                tags_str = ",".join(tags_list)
                
                # Publication date
                pub_date = datetime.now().date() - timedelta(days=random.randint(30, 3650))
                
                # Check flags
                featured = random.random() < 0.15
                trending = random.random() < 0.15
                best_seller = random.random() < 0.15
                cover_rel_path = generate_book_cover(title, author, cat_name, isbn)
                
                book = Book.objects.create(
                    category=cat_obj,
                    title=title,
                    slug=slugify(f"{title}-{isbn}"),
                    subtitle=subtitle,
                    author=author,
                    publisher=random.choice(famous_publishers),
                    publication_date=pub_date,
                    isbn=isbn,
                    language='English',
                    edition=edition,
                    subcategory=f"General {cat_name}",
                    description=f"An essential and widely recommended resource, '{title}: {subtitle}' provides authoritative depth and practical guidance. Ideal for professionals, students, and hobbyists alike, this {fmt.lower()} covers core paradigms, advanced frameworks, and real-world case studies in {cat_name}.",
                    price=price,
                    discount=discount,
                    rating=rating,
                    reviews_count=reviews_count,
                    pages=pages,
                    cover_image=cover_rel_path,
                    stock=stock,
                    available=available,
                    tags=tags_str,
                    format=fmt,
                    featured=featured,
                    trending=trending,
                    best_seller=best_seller
                )
                
                # Seed Reviews for some books
                if idx < 3: # 3 books per category get 2 reviews
                    # We can use or create a mock user
                    User = get_user_model()
                    mock_user1, _ = User.objects.get_or_create(email='reviewer1@example.com', defaults={'first_name': 'Reviewer', 'last_name': 'One'})
                    mock_user2, _ = User.objects.get_or_create(email='reviewer2@example.com', defaults={'first_name': 'Reviewer', 'last_name': 'Two'})
                    
                    Review.objects.create(
                        book=book,
                        user=mock_user1,
                        rating=random.randint(4, 5),
                        comment=f"Absolutely loved reading this! The explanations are extremely clear and well laid out. Highly recommended for anyone studying {cat_name}."
                    )
                    Review.objects.create(
                        book=book,
                        user=mock_user2,
                        rating=random.randint(3, 5),
                        comment=f"Very insightful book. It has practical examples and step-by-step walk-throughs. Good quality production and print."
                    )
                
                book_objects.append(book)
        
        self.stdout.write(f"Created {len(book_objects)} books in the database.")
        
        # Seed Blog Posts
        self.stdout.write("Seeding blog posts...")
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            admin_user = User.objects.create_user(
                email='admin@bookstore.com',
                first_name='Admin',
                last_name='Staff',
                is_staff=True,
                is_superuser=True,
                password='adminpassword123'
            )
            
        blog_data = [
            ("The Future of Web Development with Python and Django", "django-future",
             "Django remains one of the most stable and developer-friendly frameworks in existence. In this post, we discuss the roadmap for Django 5.x, async database backends, and how the MVT architecture is evolving to accommodate high-frequency WebSocket notifications and REST interfaces."),
            ("Why Stoicism is the Ultimate Mindset for Modern Software Engineers", "stoic-engineer",
             "Bugs, server outages, changing requirements. Modern software development is full of unexpected challenges. Drawing on ancient wisdom from Marcus Aurelius and Seneca, we explore how practicing Stoic acceptance and focus can make you a more resilient, calm, and productive coder."),
            ("Mastering Data Science: A Roadmap for Beginners", "data-science-roadmap",
             "Data is the new oil, but how do you extract value from it? We provide a comprehensive learning path starting from Python basics and SQL queries, moving into exploratory data analysis with Pandas, and culminating in machine learning models and data visualization strategies."),
            ("The AI Revolution: How Generative LLMs are Reshaping Modern Literature", "ai-literature",
             "From autocomplete recommendations to entire co-authored novels, Artificial Intelligence is rapidly changing the publishing landscape. We investigate the ethical implications, creative partnerships, and copyright challenges of AI-assisted writing in the 21st century.")
        ]
        
        for b_title, b_slug, b_content in blog_data:
            blog_cover = generate_book_cover(b_title, "Admin Staff", "Blog", b_slug)
            
            BlogPost.objects.create(
                title=b_title,
                slug=b_slug,
                content=b_content,
                author=admin_user,
                cover_image=blog_cover,
                published_date=timezone.now() - timedelta(days=random.randint(1, 10))
            )
        self.stdout.write("Seeded blog posts.")
        self.stdout.write(self.style.SUCCESS('Successfully seeded the Bookstore database!'))
