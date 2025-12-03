using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace Smart_POS_Back.Models;

[Table("usuarios")]
public class Usuario
{
    [Key]
    [Column("id")]
    public int Id { get; set; }

    [Column("username")]
    public string Username { get; set; } = string.Empty;

    [Column("password")]
    public string Password { get; set; } = string.Empty;

    [Column("rol")]
    public string Rol { get; set; } = "cajero";
    
    // Relación: Un usuario puede tener muchas ventas (Opcional, pero útil)
    [JsonIgnore] // Para evitar ciclos infinitos al enviar JSON
    public List<Venta>? Ventas { get; set; }
}