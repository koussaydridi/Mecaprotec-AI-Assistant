import 'package:ChatMPA/pages/ChatPageAdmin.dart';
import 'package:flutter/material.dart';
import 'package:ChatMPA/components/My_botton.dart';
import 'package:ChatMPA/components/Text_field.dart';
import 'package:http/http.dart'
    as http; // Assurez-vous d'importer le package http
import 'dart:convert';
import 'package:ChatMPA/pages/config.dart';
import 'package:ChatMPA/pages/Chatpage.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> with TickerProviderStateMixin {
  final usernameController = TextEditingController();
  final passwordController = TextEditingController();

  late AnimationController _logoController;
  late Animation<double> _logoAnimation;

  late AnimationController _formController;
  late Animation<Offset> _formOffset;

  @override
  void initState() {
    super.initState();
    usernameController.addListener(() {
      setState(() {});
    });
    passwordController.addListener(() {
      setState(() {});
    });

    _logoController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1000),
    );
    _logoAnimation = CurvedAnimation(
      parent: _logoController,
      curve: Curves.easeOutBack,
    );
    _logoController.forward();

    _formController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    );
    _formOffset = Tween<Offset>(
      begin: const Offset(0, 1),
      end: Offset.zero,
    ).animate(
      CurvedAnimation(parent: _formController, curve: Curves.decelerate),
    );

    Future.delayed(const Duration(milliseconds: 300), () {
      _formController.forward();
    });
  }

  bool get isFormValid {
    print(
      'isFormValid: ${usernameController.text.trim().isNotEmpty && passwordController.text.isNotEmpty}',
    );
    return usernameController.text.trim().isNotEmpty &&
        passwordController.text.isNotEmpty;
  }

  @override
  void dispose() {
    _logoController.dispose();
    _formController.dispose();
    super.dispose();
  }
  // ... (tout le haut reste identique)

  // Connexion
  void signIn() async {
    final username = usernameController.text.trim();
    final password = passwordController.text;

    if (username.isEmpty || password.isEmpty) {
      showDialog(
        context: context,
        builder:
            (context) => AlertDialog(
              title: const Text("Erreur ❌"),
              content: const Text("Veuillez remplir tous les champs"),
            ),
      );
      return;
    }

    final url = Uri.parse('http://$serverIp:8000/auth/login');

    try {
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'username': username, 'password': password}),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final userId = data['user_id'].toString();
        final userRole = data['role'].toString();

        print("Données reçues: $data");
        print("Connexion réussie: ${data['message']}");

        if (userRole == 'admin') {
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(
              builder:
                  (context) => ChatPageAdmin(
                    nomUtilisateur: username,
                    idUtilisateur: userId,
                  ),
            ),
          );
        } else {
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(
              builder:
                  (context) =>
                      ChatPage(nomUtilisateur: username, idUtilisateur: userId),
            ),
          );
        }
      } else {
        print("Erreur de statut HTTP: ${response.statusCode}");
        showDialog(
          context: context,
          builder:
              (context) => AlertDialog(
                title: const Text("Erreur de connexion"),
                content: Text("Nom d'utilisateur ou mot de passe incorrect."),
              ),
        );
      }
    } catch (e) {
      print("Erreur de connexion: $e");
      showDialog(
        context: context,
        builder:
            (context) => AlertDialog(
              title: const Text("Erreur de connexion"),
              content: Text("Détails : $e"),
            ),
      );
    }
  } // ← Cette accolade manquait !

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        height: double.infinity,
        width: double.infinity,
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            colors: [Color(0xffB81736), Color(0xff281537)],
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
          ),
        ),
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 25.0, vertical: 60),
          child: Column(
            children: [
              // Logo avec animation
              ScaleTransition(
                scale: _logoAnimation,
                child: Image.asset('lib/images/logo.png', height: 100),
              ),
              const SizedBox(height: 30),

              // Texte d'accueil
              FadeTransition(
                opacity: _logoAnimation,
                child: const Text(
                  'Welcome To Mecaprotec Aréo',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
              const SizedBox(height: 40),

              // Animation du formulaire
              SlideTransition(
                position: _formOffset,
                child: Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(15),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      // Username
                      Mytextfiled(
                        controller: usernameController,
                        hintText: 'Votre nom d\'utilisateur',
                        obscureText: false,
                        prefixIcon: Icons.man,
                      ),
                      const SizedBox(height: 20),

                      // Password
                      Mytextfiled(
                        controller: passwordController,
                        hintText: 'Mot de passe',
                        obscureText: true,
                        prefixIcon: Icons.lock,
                      ),
                      const SizedBox(height: 10),

                      // Bouton login
                      MyBotton(onTap: signIn, text: 'Se connecter'),
                      const SizedBox(height: 20),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
