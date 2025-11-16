import 'package:flutter/material.dart';

class CustomButton extends StatelessWidget {
  final Color accentColor;
  final Color mainColor;
  final String text;
  final IconData? icon; // Nouveau paramètre pour l'icône
  final double width; // Nouveau paramètre pour la largeur
  final double height; // Nouveau paramètre pour la hauteur

  final VoidCallback onPress;

  const CustomButton({
    Key? key,
    required this.accentColor,
    required this.text,
    required this.mainColor,
    this.icon,
    this.width = 10, // Valeur par défaut plus petite
    this.height = 10, // Valeur par défaut plus petite
    required this.onPress,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onPress,
      child: Container(
        decoration: BoxDecoration(
          border: Border.all(color: accentColor),

          color: mainColor,
          borderRadius: BorderRadius.circular(50),
        ),
        width: MediaQuery.of(context).size.width * 0.6,
        padding: const EdgeInsets.all(15),
        child:
            icon != null
                ? Icon(
                  icon,
                  color: accentColor,
                ) // Affiche l'icône si elle existe
                : Text(
                  text.toUpperCase(),
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    color: accentColor,
                    fontSize: 12, // Taille de police réduite
                  ),
                ),
      ),
    );
  }
}
