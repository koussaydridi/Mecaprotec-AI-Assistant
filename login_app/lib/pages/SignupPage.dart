import 'package:flutter/material.dart';
import 'package:ChatMPA/components/My_botton.dart';
import 'package:ChatMPA/components/Text_field.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:ChatMPA/pages/config.dart';

class SignupPage extends StatelessWidget {
  SignupPage({super.key});

  // Les contrôleurs de texte
  final usernameController = TextEditingController();
  final firstNameController = TextEditingController();
  final passwordController = TextEditingController();
  final confirmPasswordController = TextEditingController();
  final emailController = TextEditingController();
  final phoneController = TextEditingController();
  final roleController = TextEditingController();

  @override
  Widget build(BuildContext context) {
    // ✅ Fonction d'inscription à l'intérieur de build()
    void signUp() async {
      final username = usernameController.text.trim();
      final password = passwordController.text.trim();
      final confirmPassword = confirmPasswordController.text.trim();
      final email = emailController.text.trim();
      final firstName = firstNameController.text.trim();
      final phone = phoneController.text.trim();
      final role = roleController.text.trim();

      if (username.isEmpty ||
          password.isEmpty ||
          email.isEmpty ||
          confirmPassword.isEmpty) {
        showDialog(
          context: context,
          builder:
              (context) => const AlertDialog(
                title: Text("Erreur ❌"),
                content: Text("Veuillez remplir tous les champs."),
              ),
        );
        return;
      }

      if (password != confirmPassword) {
        showDialog(
          context: context,
          builder:
              (context) => const AlertDialog(
                title: Text("Erreur ❌"),
                content: Text("Les mots de passe ne correspondent pas."),
              ),
        );
        return;
      }

      final url = Uri.parse(
        "http://$serverIp:8000/auth/register",
      ); // Assure-toi que l'URL est correcte

      try {
        final response = await http.post(
          url,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'username': username,
            'password': password,
            'email': email,
            'first_name': firstName,
            'phone': phone,
            'role': role,
          }),
        );

        if (response.statusCode == 200 || response.statusCode == 201) {
          final data = jsonDecode(response.body);

          print("Inscription réussie: ${data['message']}");
          showDialog(
            context: context,
            builder:
                (context) => const AlertDialog(
                  title: Text("Succès ✅ "),
                  content: Text("Inscription réussie."),
                ),
          );
        } else {
          final data = jsonDecode(response.body);

          showDialog(
            context: context,
            builder:
                (context) => AlertDialog(
                  title: const Text("Erreur ❌"),
                  content: Text(data['message'] ?? 'Une erreur est survenue.'),
                ),
          );
        }
      } catch (e) {
        print("Erreur d'inscription: $e");
      }
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text("Inscription"),
        backgroundColor: Colors.white,
        centerTitle: true,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () {
            Navigator.pop(context);
          },
        ),
      ),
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
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Mytextfiled(
                controller: firstNameController,
                hintText: 'First name',
                obscureText: false,
                prefixIcon: Icons.man,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: usernameController,
                hintText: 'User name',
                obscureText: false,
                prefixIcon: Icons.man,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: roleController,
                hintText: 'Role',
                obscureText: false,
                prefixIcon: Icons.policy,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: emailController,
                hintText: 'Email',
                obscureText: false,
                prefixIcon: Icons.mail,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: passwordController,
                hintText: 'Password',
                obscureText: true,
                prefixIcon: Icons.lock,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: confirmPasswordController,
                hintText: 'Confirm Password',
                obscureText: true,
                prefixIcon: Icons.lock,
              ),
              const SizedBox(height: 20),
              Mytextfiled(
                controller: phoneController,
                hintText: 'Phone',
                obscureText: false,
                prefixIcon: Icons.phone,
              ),
              const SizedBox(height: 20),
              MyBotton(text: 'Inscription', onTap: signUp),
            ],
          ),
        ),
      ),
    );
  }
}
