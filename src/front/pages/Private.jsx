import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

export const Private = () => {
    const navigate = useNavigate();
    const [mensaje, setMensaje] = useState("Cargando...");

    useEffect(() => {

        const token = sessionStorage.getItem("token");

        if (!token) {

            navigate("/login");
            return;
        }

        fetch(import.meta.env.VITE_BACKEND_URL + "/private", {
            method: "GET",
            headers: {
                "Authorization": "Bearer " + token // 
            }
        })
            .then(response => {
                if (!response.ok) {
                    sessionStorage.removeItem("token");
                    navigate("/login");
                }
                return response.json();
            })
            .then(data => {
                setMensaje(data.msg);
            })
            .catch(error => console.error("Error:", error));

    }, [navigate]);

    return (
        <div className="container mt-5 text-center">
            <h1>Área Privada VIP</h1>
            <div className="alert alert-success mt-4">
                {mensaje}
            </div>
            <p>¡Solo los usuarios autenticados pueden ver esta página!</p>
        </div>
    );
};